#!/usr/bin/env python3
"""Verify a release archive against source examples and required localized files."""
import argparse
from pathlib import Path
import subprocess
import zipfile

from backfill_package import RUNTIME_DIRS, check_packaged_models, graphics_notices
from check_localization_release import PACKAGE_357_VERSIONS, localized_identity, package_357_sources, read_version


parser = argparse.ArgumentParser()
parser.add_argument('archive', type=Path)
parser.add_argument('--windows-checkout', action='store_true',
                    help='按 Git 属性生成 Windows 检出字节，供 Linux 发布任务复核 Windows 包')
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]


def source_bytes(source: Path) -> bytes:
    if not args.windows_checkout:
        return source.read_bytes()
    # 交给 Git 应用 text/eol 属性；不能统一替换换行，否则会漏检模型或二进制损坏。
    path = source.relative_to(root).as_posix()
    return subprocess.run(
        ['git', '-C', str(root), '-c', 'core.autocrlf=true', '-c', 'core.eol=crlf',
         'cat-file', '--filters', 'HEAD:' + path],
        check=True, capture_output=True,
    ).stdout


with zipfile.ZipFile(args.archive) as archive:
    bad = archive.testzip()
    if bad:
        raise SystemExit(f'Corrupt archive entry: {bad}')
    names = archive.namelist()
    if len(names) != len(set(names)):
        raise SystemExit('Duplicate archive entries')
    roots = {n.split('/')[0] for n in names if '/' in n}
    if len(roots) != 1:
        raise SystemExit('Expected one package root')
    prefix = roots.pop() + '/'
    version = read_version()
    if version in PACKAGE_357_VERSIONS:
        # 保留 CPack 与历史标签目录。新版公开 ZIP 须使用精确的五平台名称，并核对随包 README。
        about = (root / 'src/gui_and_draw/MainVSPScreen.cpp').read_text(encoding='utf-8')
        tag = localized_identity(version, about)
        if not prefix.startswith(f'OpenVSP-{tag}-'):
            from native_plan import asset_name, platforms_for
            names_for_version = {asset_name(version, p['platform']) for p in platforms_for(version)}
            if args.archive.name not in names_for_version or prefix != args.archive.stem + '/':
                raise SystemExit('Package root differs from the localized source version')
            if f'当前汉化版本：`{tag}`' not in archive.read(prefix + 'README_zh-CN.md').decode('utf-8'):
                raise SystemExit('Package root has no matching localized revision')
        for path in package_357_sources(version):
            if not (root / path).is_file():
                raise SystemExit(f'Missing package source: {path}')
    suffix = '.exe' if prefix + 'vsp.exe' in names else ''
    for executable in ('vsp', 'vspscript', 'vspaero', 'vspviewer', 'vsploads'):
        if prefix + executable + suffix not in names:
            raise SystemExit(f'Missing executable: {executable}{suffix}')
    for name in ('README.md', 'README_zh-CN.md', 'AGENTS.md', 'LICENSE', 'CHANGELOG.md', 'vspIcon.png',
                 'THIRD_PARTY_NOTICES.md'):
        if archive.read(prefix + name) != source_bytes(root / name):
            raise SystemExit(f'Packaged document differs: {name}')
    if not (root / 'docs').is_dir():
        raise SystemExit('Missing source documentation directory: docs')
    for source in sorted((root / 'docs').rglob('*')):
        if source.is_file():
            name = source.relative_to(root).as_posix()
            if archive.read(prefix + name) != source_bytes(source):
                raise SystemExit(f'Packaged document differs: {name}')
    examples = [p for p in (root / 'examples').rglob('*') if p.is_file()]
    python_models = (root / 'src/python_api/packages').rglob('*.vsp3')
    source_names = (path.relative_to(root).as_posix() for path in [*examples, *python_models])
    try:
        check_packaged_models(archive, version, source_names)
        for destination, original in graphics_notices(archive, prefix, version).items():
            if prefix + destination not in names or archive.read(prefix + destination) != source_bytes(root / original):
                raise SystemExit(f'Missing or changed license: {destination}')
    except ValueError as error:
        raise SystemExit(str(error)) from error
    for source in examples:
        name = prefix + 'Official_Examples/' + source.relative_to(root / 'examples').as_posix()
        if archive.read(name) != source_bytes(source):
            raise SystemExit(f'Packaged example differs: {name}')
        relative = source.relative_to(root / 'examples')
        if relative.parts[0] in RUNTIME_DIRS:
            runtime_name = prefix + relative.as_posix()
            if runtime_name not in names or archive.read(runtime_name) != source_bytes(source):
                raise SystemExit(f'Missing or changed runtime resource: {runtime_name}')
    # 帮助页直接安装到 help/，图片则保留 images/ 下的相对路径。
    help_dir = root / 'src/help'
    resources = [help_dir / 'vsp_help', help_dir / 'github-pandoc.css']
    resources.extend(path for path in (help_dir / 'images').rglob('*') if path.is_file())
    resources.extend((help_dir / 'html').glob('*.html'))
    for source in resources:
        relative = source.relative_to(help_dir).as_posix().removeprefix('html/')
        name = prefix + 'help/' + relative
        if archive.read(name) != source_bytes(source):
            raise SystemExit(f'Packaged help differs: {name}')
    print(f'Archive verified: {args.archive.name}; {len(examples)} unchanged example files')
