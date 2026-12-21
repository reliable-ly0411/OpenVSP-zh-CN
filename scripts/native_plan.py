#!/usr/bin/env python3
"""An explicit, immutable source/new-tag contract for all five native targets."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys

from backfill_plan import RELEASES as HISTORICAL_RELEASES
from upstream_release_notes import upstream_release_notes

# 按公开标签固定提交。单平台预发布已占用序号，内部试编不递增。
RELEASES = HISTORICAL_RELEASES + (
    ('3.56.0', '3.56.0-zh-CN.rc.43', '0a0ffb05c8564248b0ca2b9fc869ca49643a6924'),
    ('3.57.0', '3.57.0-zh-CN.rc.2', 'df9189dc79db641dbe65a902b8b8ec3a1059e79a'),
    ('3.57.1', '3.57.1-zh-CN.rc.2', '0cf41df969cd22da8809b09421968ab6120d21b6'),
)

TAG_RE = re.compile(r'^(?P<version>[0-9]+\.[0-9]+\.[0-9]+)-zh-CN\.rc\.(?P<revision>[1-9][0-9]*)$')
PLATFORMS = (
    dict(platform='Ubuntu-24.04_amd64', runner='ubuntu-24.04', arch='x86_64', python='3.12', llvm=''),
    dict(platform='Ubuntu-24.04_arm64-Python3.12', runner='ubuntu-24.04-arm', arch='aarch64', python='3.12', llvm=''),
    dict(platform='win64', runner='windows-2022', arch='x86_64', python='3.11', llvm=''),
    dict(platform='macOS-14-arm64-Python3.11', runner='macos-14', arch='arm64', python='3.11', llvm='16'),
    dict(platform='macOS-15-x86_64-Python3.11', runner='macos-15-intel', arch='x86_64', python='3.11', llvm='16'),
)
# Public archive spellings follow https://openvsp.org/download.php (2026-10-19).
# Keep actual target OS/CPU/ABI and ZIP format; internal job IDs stay unchanged.
# Ubuntu ARM64 is a downstream target, not an official prebuilt distribution.
ARCHIVE_PLATFORMS = {
    'Ubuntu-24.04_amd64': 'Ubuntu-24.04_amd64',
    'Ubuntu-24.04_arm64-Python3.12': 'Ubuntu-24.04_arm64-Python3.12',
    'win64': 'win64-Python3.11',
    'macOS-14-arm64-Python3.11': 'macos-14-ARM64-Python3.11',
    'macOS-15-arm64-Python3.11': 'macos-15-ARM64-Python3.11',
    'macOS-15-x86_64-Python3.11': 'macos-15-intel-X64-Python3.11',
}
REQUIRED_CHECKS = {
    'native architecture', 'dependency closure / RPATH', 'Chinese CLI help',
    'AngelScript model smoke', 'model-name roundtrip', 'Unicode filename and persisted names',
    'custom geometry from empty cwd',
    'Unicode STL export and triangle validation', 'CompGeom and VSPAERO CLI analysis',
    'Python extension import/version', 'fresh requirements install/import',
    'source examples/help/documents byte equality', 'ZIP integrity', 'privacy scan',
    'unchanged tracked source',
}


def platforms_for(version):
    # 3.56.0 和 3.57.x 的两种 Mac 都用 macOS 15。旧版本保留原有平台 ID 和下载名。
    if version in ('3.56.0', '3.57.0', '3.57.1'):
        return tuple(dict(p, platform='macOS-15-arm64-Python3.11', runner='macos-15')
                     if p['arch'] == 'arm64' else p for p in PLATFORMS)
    return PLATFORMS


def next_public_tag(version):
    # 只从已核实的公开 RC 推进。旧五族的基线早于 RC 命名，按原规则处理。
    baseline = next(tag for v, tag, _ in RELEASES if v == version)
    revision = family_revision(baseline, version)
    if revision is not None:
        return f'{version}-zh-CN.rc.{revision + 1}'


def validate_inputs(source_sha, new_tag):
    if not re.fullmatch('[0-9a-f]{40}', source_sha):
        raise ValueError('source_sha must be an exact lowercase 40-character commit')
    match = TAG_RE.fullmatch(new_tag)
    if not match or match['version'] not in {v for v, _, _ in RELEASES}:
        raise ValueError('new_tag must be a supported <version>-zh-CN.rc.<positive integer>')
    expected = next_public_tag(match['version'])
    if expected and new_tag != expected:
        raise ValueError('new_tag must increment the published revision by one: ' + expected)
    return match['version']


def asset_name(version, platform):
    if version not in {v for v, _, _ in RELEASES} or platform not in {p['platform'] for p in platforms_for(version)}:
        raise ValueError('Unsupported version family or native platform')
    return f'OpenVSP-{version}-{ARCHIVE_PLATFORMS[platform]}-zh-CN.zip'


def matrix(source_sha, new_tag):
    version = validate_inputs(source_sha, new_tag)
    return {'include': [dict(version=version, tag=new_tag, sha=source_sha, **p) for p in platforms_for(version)]}


def family_revision(tag, version):
    """Ignore other tag families, but never silently ignore a malformed family RC."""
    if not isinstance(tag, str):
        raise ValueError('Release tag must be a string')
    if not tag.startswith(version + '-zh-CN.rc.'):
        return None
    match = TAG_RE.fullmatch(tag)
    if not match:
        raise ValueError('Malformed release candidate tag in this version family: ' + tag)
    return int(match['revision'])


def validate_source(source, source_sha, new_tag):
    version = validate_inputs(source_sha, new_tag)
    def git(*args):
        return subprocess.check_output(['git', '-C', str(source), *args], text=True).strip()
    if git('rev-parse', 'HEAD') != source_sha:
        raise ValueError('Checked-out source does not match source_sha')
    if git('rev-parse', '--is-shallow-repository') != 'false':
        raise ValueError('Family ancestry requires a full-history checkout with all tags')
    _, base_tag, baseline = next(row for row in RELEASES if row[0] == version)
    if family_revision(base_tag, version) and git('rev-parse', f'refs/tags/{base_tag}^{{commit}}') != baseline:
        raise ValueError('Published family tag differs from its pinned commit')
    subprocess.run(['git', '-C', str(source), 'merge-base', '--is-ancestor', baseline, source_sha], check=True)
    revision = family_revision(new_tag, version)
    previous = []
    # 已固定公开基线时，其他 Git 标签可能只是内部占位。这里只复核目标
    # 是否冲突，公开前再按 Release 目录核对最新公开序号和祖先。
    tags = git('tag', '--list', new_tag) if next_public_tag(version) else git('tag', '--list')
    for tag in tags.splitlines():
        current = family_revision(tag, version)
        if current is None:
            continue
        if tag == new_tag:
            if git('rev-parse', f'refs/tags/{tag}^{{commit}}') != source_sha:
                raise ValueError('Existing target tag does not match the exact source')
            continue  # Same-SHA interrupted draft recovery; promotion checks draft state.
        previous.append((current, tag))
    if previous:
        latest_revision, latest_tag = max(previous)
        if revision <= latest_revision:
            raise ValueError('new_tag must increment the latest revision in its version family')
        subprocess.run(['git', '-C', str(source), 'merge-base', '--is-ancestor',
                        f'refs/tags/{latest_tag}^{{commit}}', source_sha], check=True)
    text = (source / 'src/cmake/VSP_Version.cmake').read_text(encoding='utf-8')
    actual = '.'.join(re.search(rf'SET\(\s*VSPVER_{key}\s+(\d+)\s*\)', text)[1]
                      for key in ('MAJOR', 'MINOR', 'PATCH'))
    if actual != version:
        raise ValueError('Tag version does not match source version')
    if git('status', '--porcelain', '--untracked-files=no'):
        raise ValueError('Tracked source files changed')
    return version


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    args = parser.parse_args()
    if os.environ.get('GITHUB_ACTIONS') == 'true' and os.environ.get('GITHUB_REF') != 'refs/heads/main':
        raise ValueError('Native builds require the reviewed main workflow')
    source_sha, tag = os.environ['SOURCE_SHA'], os.environ['NEW_TAG']
    version = validate_source(args.source, source_sha, tag)
    if next_public_tag(version):
        entry, original = upstream_release_notes(version)
        subprocess.run(['git', '-C', str(args.source), 'merge-base', '--is-ancestor',
                        entry['upstream_sha'], source_sha], check=True)
        if (args.source / f'docs/upstream-release-notes/{version}.md').read_bytes() != original.encode('utf-8'):
            raise ValueError('Source changelog section differs from reviewed upstream notes')
    # 工作流还会调用候选自带的检查。先用可信工具独立核对，避免版本线漂移。
    guard = Path(__file__).with_name('check_localization_release.py')
    subprocess.run([sys.executable, '-I', str(guard), '--source', str(args.source),
                    '--expected-tag', tag, '--release-candidate'], check=True)
    result = matrix(source_sha, tag)
    if output := os.environ.get('GITHUB_OUTPUT'):
        with open(output, 'a', encoding='utf-8') as f:
            f.write('matrix=' + json.dumps(result, separators=(',', ':')) + '\n')
            f.write('version=' + version + '\n')
    print(f'Validated {tag}: five native targets from {source_sha}; historical releases are untouched')


if __name__ == '__main__':
    main()
