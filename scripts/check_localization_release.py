#!/usr/bin/env python3
"""Fail closed when a localized OpenVSP tree is not ready to release."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path, PurePosixPath


ROOT = Path(__file__).resolve().parents[1]
VERSION_FILE = ROOT / "src" / "cmake" / "VSP_Version.cmake"
RELEASE_NOTES_FILE = ROOT / "README_zh-CN.md"
TAG_RE = re.compile(
    r"^(?P<version>\d+\.\d+\.\d+)(?:-Codex-AI-zh-CN(?:-r[1-9]\d*|-auto\.(?P<upstream>[0-9a-f]{12}))?|-zh-CN\.rc\.[1-9]\d*|-zh-CN\.(?:dev|candidate)\.[0-9a-f]{12})$"
)


# 只列已逐标签核对过的安装布局。新补丁版先核对官方示例、许可和窗口资源。
PACKAGE_357_VERSIONS = ("3.57.0", "3.57.1")
# 同步时此脚本会被单独复制并以 -I 运行，可信提交不能从待检查树读取。
RELEASE_BASES = {
    "3.56.0": "ca4958f2cf98d5e787a2a3fa37efb497e4903902",
    "3.57.0": "fc634bd2a78fecacca834448ce028add1caad7ee",
    "3.57.1": "db456f703b28991c9fe269a393a297ef12c030aa",
}
AIRSHOW_VERSIONS = tuple(RELEASE_BASES)
AIRSHOW_356_MODELS = {
    'Community_Vans_RV-12.vsp3': '289590c6090a2e9b25578c4330b0aeaa1c5fd2a4e11de824caa1786b32f68e80',
    'NASA_N2A_Hybrid_Wing_Body.vsp3': '542d720d0131f0c46e8438c566ef878da5b4ce1091ea65bf3a6ac702e34ec2c3',
    'NASA_Six-Passenger_Tiltwing_UAM.vsp3': 'b50187604f1d170445a6abe8e97f8edb61b82514bccab23ce22ab88dd4719aa6',
    'NASA_X-57_Maxwell_Simplified_CRM_v4.4.1.vsp3': '4ff64f38baf3648806d99855b2f26519ad643f5fc6272617950921f78e8fe3b6',
    'Uber_eCRM-002_Lift-Plus-Cruise.vsp3': 'a5221c9ce64b3fdaaf4df6e9b7df96371be205ff2e640050b0a8fb95a16c421d',
}


def check_release_origin(version: str, metadata: dict) -> None:
    tag = f"OpenVSP_{version}"
    expected = {
        "repository": "OpenVSP/OpenVSP",
        "base_commit": RELEASE_BASES[version],
        "source_kind": "version-tag",
    }
    for field, value in expected.items():
        if metadata.get(field) != value:
            raise SystemExit(f"候选来源不符：{field} 应为 {value}")
    if metadata.get("source_ref") not in (tag, f"refs/tags/{tag}"):
        raise SystemExit(f"候选来源不符：source_ref 应指向官方标签 {tag}")


def check_snapshot_origin(version: str, identity: str, metadata: dict) -> None:
    # 官方版本标签只确定候选类别，不能据此沿用公开 RC 的身份。
    ref = metadata.get("source_ref", "")
    sha = metadata.get("base_commit", "")
    tag = re.fullmatch(r"(?:refs/tags/)?OpenVSP_(\d+\.\d+\.\d+)", ref)
    kind = "candidate" if tag else "dev"
    if (metadata.get("repository") != "OpenVSP/OpenVSP" or not ref
            or metadata.get("source_kind") != ("version-tag" if tag else "development-snapshot")
            or metadata.get("upstream_publication_verified") is not False
            or (tag and tag[1] != version) or not re.fullmatch("[0-9a-f]{40}", sha)
            or (re.fullmatch("[0-9a-f]{7,40}", ref) and not sha.startswith(ref))
            or identity != f"{version}-zh-CN.{kind}.{sha[:12]}"):
        raise SystemExit("源码候选标识与上游版本、提交或来源类别不符")


def package_357_sources(version):
    """逐版核对包中必须有对应来源的文件，旧版说明不能替代本版说明。"""
    return (
        "src/external/dejavu/LICENSE", "THIRD_PARTY_NOTICES.md",
        f"docs/upstream-release-notes/{version}.md",
        "examples/README_zh-CN.md", "examples/Complete_Aircraft/SOURCES_AND_LICENSES.md",
        "examples/data/manual_fig7.mdc", "examples/scripts/python/datcom2vsp.py",
        "examples/scripts/python/VnV/TestInterference.vsp3",
    )


def check_model_bytes(files):
    if set(files) != set(AIRSHOW_356_MODELS):
        raise ValueError("The bundle may contain only the five reviewed Airshow model files")
    for name, data in files.items():
        if hashlib.sha256(data).hexdigest() != AIRSHOW_356_MODELS[name]:
            raise ValueError("Airshow model bytes differ from reviewed source: " + name)


def check_source_models(path):
    check_model_bytes({model.name: model.read_bytes() for model in path.iterdir()
                       if model.suffix.lower() == ".vsp3"})


def check_archive_models(archive):
    files = {}
    for entry in archive.infolist():
        parts = PurePosixPath(entry.filename).parts
        if (len(parts) < 4 or parts[1:3] != ("Official_Examples", "Complete_Aircraft")
                or not parts[-1].lower().endswith(".vsp3")):
            continue
        if len(parts) != 4 or parts[-1] in files:
            raise ValueError("Additional or duplicate Airshow model entry: " + entry.filename)
        files[parts[-1]] = archive.read(entry)
    check_model_bytes(files)


# Only the reviewed source identities omit the old downstream Windows resource.
# Each entry is the Git blob ID of src/vsp/CMakeLists.txt at its official version tag.
STOCK_WINDOW_RESOURCE_BLOBS = {
    "3.56.0": "1cad6c9de584d302eb6c23a0240ba879c61e20d2",
    "3.57.0": "5947fa110b763a439a824217b1ce455736917589",
    "3.57.1": "5947fa110b763a439a824217b1ce455736917589",
}


def check_stock_window_resources(root: Path, version: str) -> None:
    """Require the exact official target and no downstream resource template."""
    # Windows 检出可能转换换行，按 Git 中的 LF 内容核对。
    cmake = (root / "src/vsp/CMakeLists.txt").read_bytes().replace(b"\r\n", b"\n")
    blob = b"blob " + str(len(cmake)).encode("ascii") + b"\0" + cmake
    if hashlib.sha1(blob).hexdigest() != STOCK_WINDOW_RESOURCE_BLOBS[version]:
        raise SystemExit(f"{version} 原版窗口资源校验失败：src/vsp/CMakeLists.txt")
    if (root / "src/vsp/vsp.rc.in").exists():
        raise SystemExit(f"{version} 原版窗口资源校验失败：不应包含下游 vsp.rc.in")


def read_version() -> str:
    text = VERSION_FILE.read_text(encoding="utf-8")
    values = {}
    for key in ("MAJOR", "MINOR", "PATCH"):
        match = re.search(rf"SET\(\s*VSPVER_{key}\s+(\d+)\s*\)", text)
        if not match:
            raise SystemExit(f"无法从 {VERSION_FILE} 读取 VSPVER_{key}")
        values[key] = match.group(1)
    return f"{values['MAJOR']}.{values['MINOR']}.{values['PATCH']}"


def require_text(path: str, needle: str) -> None:
    content = (ROOT / path).read_text(encoding="utf-8")
    if needle not in content:
        raise SystemExit(f"本地化守卫失败：{path} 缺少 {needle!r}")


def verify_bundled_model_data() -> tuple[int, int]:
    """Read the bundled models without translating or rewriting their names."""
    examples_dir = ROOT / "examples" / "Complete_Aircraft"
    models = sorted(examples_dir.glob("*.vsp3"))
    if not models:
        raise SystemExit("整机案例缺失：没有可校验的 .vsp3 模型")
    geometry_count = 0
    for model_path in models:
        try:
            root = ET.parse(model_path).getroot()
        except (ET.ParseError, OSError) as error:
            raise SystemExit(f"整机案例 XML 不可读：{model_path.name}: {error}") from error
        # Vehicle's direct Geom children own the model names. Nested Geom nodes
        # hold implementation details such as set membership and have no name.
        geoms = root.findall("./Vehicle/Geom")
        if not geoms:
            raise SystemExit(f"整机案例缺少几何体：{model_path.name}")
        for index, geom in enumerate(geoms, 1):
            name = geom.find("ParmContainer/Name")
            if name is None or len(name):
                raise SystemExit(f"整机案例缺少纯文本名称：{model_path.name}，几何体 {index}")
            # Empty names, whitespace, literal entities and UI-looking strings
            # are opaque model data. No dictionary lookup or normalization.
            geometry_count += 1
    return len(models), geometry_count


def localized_identity(version: str, about: str) -> str:
    # 老标签直接写入关于窗口；新源码由 CMake 同时生成窗口标识和 ZIP 版本。
    cmake = ROOT / "src/CMakeLists.txt"
    source = cmake.read_text(encoding="utf-8") if cmake.is_file() else ""
    if "VSP_ZH_VERSION" in about or "VSP_ZH_VERSION" in source:
        values = re.findall(r'^[ \t]*SET\(\s*VSP_ZH_VERSION\s+"([^"\n]+)"\s*\)', source, re.MULTILINE)
        if len(values) != 1:
            raise SystemExit("src/CMakeLists.txt 必须指定唯一的 VSP_ZH_VERSION")
        identity = values[0]
        if identity == "${VSPVER_MAJOR}.${VSPVER_MINOR}.${VSPVER_PATCH}-zh-CN.rc.${VSP_ZH_RC}":
            revisions = re.findall(r"^[ \t]*SET\(\s*VSP_ZH_RC\s+([1-9][0-9]*)\s*\)", source, re.MULTILINE)
            if len(revisions) != 1:
                raise SystemExit("src/CMakeLists.txt 必须指定唯一的正整数 VSP_ZH_RC")
            identity = f"{version}-zh-CN.rc.{revisions[0]}"
        elif not re.fullmatch(rf"{re.escape(version)}-zh-CN\.(dev|candidate)\.[0-9a-f]{{12}}", identity):
            raise SystemExit("src/CMakeLists.txt 汉化版本无效或与上游版本不一致")
        require_text("src/CMakeLists.txt", 'SET( CPACK_PACKAGE_VERSION "${VSP_ZH_VERSION}" )')
        require_text("src/vsp/main.h.in", '#define VSP_ZH_VERSION "@VSP_ZH_VERSION@"')
        require_text("src/gui_and_draw/MainVSPScreen.cpp", "VSPVERSION4, VSP_ZH_VERSION")
        return identity

    literal = re.search(r'汉化版本：([^"\n]+)\\n', about)
    if not literal or not TAG_RE.fullmatch(literal[1]) or not literal[1].startswith(version + "-"):
        raise SystemExit("MainVSPScreen.cpp 汉化版本无效或与上游版本不一致")
    return literal[1]


def verify_release_notes(tag: str) -> None:
    text = RELEASE_NOTES_FILE.read_text(encoding="utf-8")
    section = re.findall(
        rf"^## {re.escape(tag)}[ \t]*$\n(?P<body>.*?)(?=^## |\Z)",
        text,
        flags=re.MULTILINE | re.DOTALL,
    )
    if len(section) != 1 or not section[0].strip():
        raise SystemExit(
            f"发布更新说明缺失：请在 {RELEASE_NOTES_FILE.name} 添加“## {tag}”章节"
        )


def main() -> None:
    global ROOT, VERSION_FILE, RELEASE_NOTES_FILE
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=ROOT, help="Source tree to inspect with trusted tooling")
    parser.add_argument("--expected-tag")
    # 兼容开发线现有命令，目标选择不会放宽窗口资源校验。
    parser.add_argument("--packaging-target", choices=("windows", "ubuntu-24.04-amd64"),
                        help="兼容旧打包命令，仍按实际来源核对资源")
    parser.add_argument("--release-candidate", action="store_true",
                        help="新构建须有唯一未发布章节，历史标签只读复核时省略")
    parser.add_argument("--print-version", action="store_true")
    args = parser.parse_args()
    ROOT = args.source.resolve()
    VERSION_FILE = ROOT / "src" / "cmake" / "VSP_Version.cmake"
    RELEASE_NOTES_FILE = ROOT / "README_zh-CN.md"

    if args.release_candidate:
        if not args.expected_tag or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+-zh-CN\.rc\.[1-9][0-9]*", args.expected_tag):
            parser.error("--release-candidate 需要精确 RC 标签")
        notes = RELEASE_NOTES_FILE.read_text(encoding="utf-8")
        if len(re.findall(r"^## 未发布[ \t]*$", notes, re.MULTILINE)) != 1:
            raise SystemExit("新候选必须保留唯一的“## 未发布”章节")

    version = read_version()
    metadata = json.loads((ROOT / ".github" / "upstream.json").read_text(encoding="utf-8"))
    if metadata.get("version") != version:
        raise SystemExit(
            f"上游基线版本 {metadata.get('version')!r} 与源码版本 {version!r} 不一致"
        )

    if args.release_candidate and version in RELEASE_BASES:
        check_release_origin(version, metadata)

    required = [
        "AGENTS.md",
        "README.md",
        "README_zh-CN.md",
        "src/gui_and_draw/VSPChinese.cpp",
        "src/gui_and_draw/VSPChinese.h",
        "vspIcon.png",
    ]
    if version in PACKAGE_357_VERSIONS:
        # 官方图形目标不引用旧版 .ico。
        required.extend(package_357_sources(version))
    else:
        required.append("vspIcon.ico")
    # main 的旧 3.56 开发快照仍保留下游模板和八份示例，仅允许做源码检查。
    legacy_snapshot = (version == "3.56.0" and metadata.get("source_kind") == "development-snapshot"
                       and metadata.get("base_commit") == RELEASE_BASES[version]
                       and (not args.expected_tag or args.expected_tag == "3.56.0-zh-CN.dev.ca4958f2cf98"))
    stock_resources = version in STOCK_WINDOW_RESOURCE_BLOBS and not legacy_snapshot
    if stock_resources:
        check_stock_window_resources(ROOT, version)
    if not stock_resources:
        required.append("src/vsp/vsp.rc.in")
    missing = [path for path in required if not (ROOT / path).is_file()]
    if missing:
        raise SystemExit("本地化守卫失败，缺少文件：" + ", ".join(missing))

    require_text("README.md", f"本仓库基于 OpenVSP {version}，")
    require_text("README_zh-CN.md", f"当前软件版本：OpenVSP {version}\n")
    require_text("AGENTS.md", f"当前官方基线：OpenVSP {version}，")

    require_text("src/gui_and_draw/MainVSPScreen.cpp", "VSPVERSION4")
    require_text(
        "src/gui_and_draw/MainVSPScreen.cpp",
        "https://github.com/reliable-ly0411/OpenVSP-zh-CN",
    )
    require_text("src/gui_and_draw/VSPChinese.cpp", "VSPTranslate")
    if not stock_resources:
        require_text("src/vsp/CMakeLists.txt", "vsp.rc.in")
    about = (ROOT / "src/gui_and_draw/MainVSPScreen.cpp").read_text(encoding="utf-8")
    if "【显著声明】" in about:
        raise SystemExit("本地化守卫失败：关于窗口仍包含旧的【显著声明】")

    if stock_resources:
        try:
            check_source_models(ROOT / "examples" / "Complete_Aircraft")
        except (OSError, ValueError) as error:
            raise SystemExit(f"整机案例许可校验失败：{error}") from error

    bundled_model_count, bundled_geometry_count = verify_bundled_model_data()

    if args.expected_tag:
        match = TAG_RE.fullmatch(args.expected_tag)
        if not match:
            raise SystemExit(
                "新预发布标签必须为 <版本>-zh-CN.rc.<递增序号>；历史标签只用于校验，"
                f"例如 {version}-zh-CN.rc.1"
            )
        if match.group("version") != version:
            raise SystemExit(f"标签版本 {match.group('version')} 与源码版本 {version} 不一致")
        # 自动预发布标签固定到官方基线，避免错误版本对应到其他源码。
        if match.group("upstream") and match.group("upstream") != metadata["base_commit"][:12]:
            raise SystemExit("自动预发布标签与官方基线提交不一致")
        verify_release_notes(args.expected_tag)

    identity = localized_identity(version, about)
    if "VSP_ZH_VERSION" in about and "-zh-CN.rc." not in identity:
        check_snapshot_origin(version, identity, metadata)
        if args.expected_tag:
            raise SystemExit("未发布的源码候选不能用于 --expected-tag 发布校验")
    if args.expected_tag and identity != args.expected_tag:
        raise SystemExit(f"MainVSPScreen.cpp 汉化版本 {identity} 与标签 {args.expected_tag} 不一致")
    # 正文中可能保留旧版文档，只有首个版本标识代表当前源码。
    markers = re.findall(r"当前汉化版本：`([^`]+)`", RELEASE_NOTES_FILE.read_text(encoding="utf-8"))
    if not markers or markers[0] != identity or (args.release_candidate and len(markers) != 1):
        raise SystemExit(f"README_zh-CN.md 当前汉化版本应为 {identity}")

    if args.print_version:
        print(version)
    else:
        print(
            f"本地化发布守卫通过：OpenVSP {version}，"
            f"整机案例 {bundled_model_count} 个，原始几何名称 {bundled_geometry_count} 项（只读校验）"
        )


if __name__ == "__main__":
    main()
