#!/usr/bin/env python3
"""Prepare a history-preserving isolated upstream candidate; no automatic promotion."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import subprocess


# Only downstream maintenance policy is retained; product scripts merge normally.
TRUSTED_POLICY_PATHS = (
    ".github/workflows", ".github/upstream.json", "AGENTS.md", "docs/RELEASING.zh-CN.md",
    "scripts/sync_upstream.py", "scripts/select_official_release.py",
    "scripts/upstream_candidate.py", "scripts/check_localization_release.py",
    "scripts/upstream_maintenance.py", "scripts/upstream_ui_report.py",
    "scripts/sync_upstream_mirror.py", "scripts/test_upstream_mirror.py",
    "scripts/test_sync_upstream.py", "scripts/test_select_official_release.py",
    "scripts/test_upstream_candidate.py", "scripts/test_workflow_policy.py",
    # Preserve the manual publisher's GUI, immutable-artifact and family gates
    # (including their local imports) even if a future upstream adds same names.
    "scripts/native_promote.py", "scripts/native_release.py", "scripts/native_plan.py", "scripts/native_abi.py",
    "scripts/native_functional.py", "scripts/backfill_plan.py", "scripts/backfill_verify.py",
    "scripts/backfill_diagnostics.py", "scripts/upstream_release_notes.py",
    "scripts/test_native_promote.py", "scripts/test_native_release.py",
    "scripts/test_upstream_release_notes.py", "docs/upstream-release-notes",
)


def git(*args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], text=True, capture_output=True, check=check)


def replace_once(path: str, pattern: str, replacement: str) -> None:
    target = Path(path)
    text, count = re.subn(pattern, lambda _: replacement, target.read_text(encoding="utf-8"))
    if count != 1:
        raise RuntimeError(f"{path} 的当前版本字段匹配 {count} 次，需要人工检查")
    target.write_text(text, encoding="utf-8")


def update_metadata(metadata: dict, upstream: str) -> str:
    version_text = Path("src/cmake/VSP_Version.cmake").read_text(encoding="utf-8")
    version = ".".join(
        re.search(rf"SET\(\s*VSPVER_{key}\s+(\d+)\s*\)", version_text).group(1)
        for key in ("MAJOR", "MINOR", "PATCH")
    )
    # Source-only identity: a version tag is not evidence of upstream publication.
    source_ref = os.environ.get("UPSTREAM_SOURCE_REF") or upstream
    release_tag = re.fullmatch(r"(?:refs/tags/)?OpenVSP_(\d+\.\d+\.\d+)", source_ref)
    if release_tag and release_tag[1] != version:
        raise ValueError("Official tag name and source software version disagree")
    kind = "candidate" if release_tag else "dev"
    build_name = f"{version}-zh-CN.{kind}.{upstream[:12]}"
    replace_once("README.md", r"本仓库基于 OpenVSP \d+\.\d+\.\d+，", f"本仓库基于 OpenVSP {version}，")
    replace_once("README_zh-CN.md", r"当前软件版本：OpenVSP \d+\.\d+\.\d+\n", f"当前软件版本：OpenVSP {version}\n")
    replace_once("README_zh-CN.md", r"当前汉化版本：`[^`]+`[^\n]*", f"当前汉化版本：`{build_name}`（源码候选，未发布）")
    replace_once(
        "AGENTS.md",
        r"当前官方基线：OpenVSP \d+\.\d+\.\d+，提交\s*`[0-9a-f]{40}`",
        f"当前官方基线：OpenVSP {version}，提交\n  `{upstream}`",
    )
    # 只在候选树替换版本定义。关于窗口、标题、命令行和 CPack 继续共用原有入口。
    replace_once(
        "src/CMakeLists.txt",
        r'(?m)^(?:SET\( VSP_ZH_RC [1-9][0-9]* \)\n)?SET\( VSP_ZH_VERSION "[^"\n]+" \)$',
        f'SET( VSP_ZH_VERSION "{build_name}" )',
    )
    previous = metadata["base_commit"]
    notes = (
        f"## 未发布\n\n## {build_name}\n\n- 自动同步官方 OpenVSP {version}：`{previous[:12]}` → `{upstream[:12]}`。\n"
        f"  [上游变更](https://github.com/{metadata['repository']}/compare/{previous}...{upstream})；\n"
        f"  上游来源：{source_ref}；{'上游版本标签候选，未核验正式发布' if release_tag else '开发快照，非官方已发布版本'}。\n"
        "  保留现有汉化，新增界面可能仍含英文；仅轻量源代码验证，不构建安装包或自动公开 Release。\n"
    )
    replace_once("README_zh-CN.md", r"## 未发布\n", notes)
    metadata.update(base_commit=upstream, version=version, source_ref=source_ref,
                    source_kind="version-tag" if release_tag else "development-snapshot",
                    upstream_publication_verified=False)
    Path(".github/upstream.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    git("add", "--", ".github/upstream.json", "README.md", "README_zh-CN.md", "AGENTS.md", "src/CMakeLists.txt")
    return version


def prepare(upstream_ref: str) -> dict:
    metadata = json.loads(Path(".github/upstream.json").read_text(encoding="utf-8"))
    localized = git("rev-parse", "HEAD").stdout.strip()
    upstream = git("rev-parse", "--verify", f"{upstream_ref}^{{commit}}").stdout.strip()
    if git("merge-base", "--is-ancestor", upstream, localized, check=False).returncode == 0:
        return {"changed": "false", "sha": localized, "upstream_sha": upstream}
    # 上游重写历史或基线损坏时停止，不能把无关历史当作正常升级。
    for tip in (localized, upstream):
        git("merge-base", "--is-ancestor", metadata["base_commit"], tip)

    merged = git("merge", "--no-ff", "--no-commit", upstream, check=False)
    print(merged.stdout + merged.stderr, end="")
    if merged.returncode not in (0, 1):
        raise RuntimeError("Git 合并失败")
    # Retain only the explicit trusted maintenance policy, not all scripts/.
    # The running sync/guard tools are copied from main before this merge.
    for path in TRUSTED_POLICY_PATHS:
        if git("cat-file", "-e", f"HEAD:{path}", check=False).returncode == 0:
            git("restore", "--source=HEAD", "--staged", "--worktree", "--", path)
    conflicts = git("diff", "--name-only", "--diff-filter=U").stdout.strip()
    if conflicts:
        raise RuntimeError(f"上游同步存在代码冲突，未创建提交或更新主分支：\n{conflicts}")

    version = update_metadata(metadata, upstream)
    return {"changed": "true", "version": version, "upstream_sha": upstream}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    # 可换成已获取的官方标签或提交，例如 refs/remotes/official/main；不接受仓库 URL。
    parser.add_argument("upstream_ref", nargs="?", default="FETCH_HEAD")
    args = parser.parse_args()
    result = prepare(args.upstream_ref)
    if output := os.environ.get("GITHUB_OUTPUT"):
        with open(output, "a", encoding="utf-8") as handle:
            for key, value in result.items():
                handle.write(f"{key}={value}\n")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
