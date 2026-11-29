#!/usr/bin/env python3
"""An explicit, immutable source/new-tag contract for all five native targets."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess

from backfill_plan import RELEASES

# Native candidates evolve independently of the immutable historical backfill.
# Official OpenVSP_3.56.0 resolves to ca4958f2cf98d5e787a2a3fa37efb497e4903902.
# Native candidates must include the localized merge of that exact upstream commit.
NATIVE_BASELINES = {version: sha for version, _, sha in RELEASES}
NATIVE_BASELINES['3.56.0'] = 'c7d406ed7e9be80fb2abf3b508d41fe830c9ee7c'

TAG_RE = re.compile(r'^(?P<version>[0-9]+\.[0-9]+\.[0-9]+)-zh-CN\.rc\.(?P<revision>[1-9][0-9]*)$')
PLATFORMS = (
    dict(platform='Ubuntu-24.04_amd64', runner='ubuntu-24.04', arch='x86_64', python='3.12', llvm=''),
    dict(platform='Ubuntu-24.04_arm64-Python3.12', runner='ubuntu-24.04-arm', arch='aarch64', python='3.12', llvm=''),
    dict(platform='win64', runner='windows-2022', arch='x86_64', python='3.11', llvm=''),
    dict(platform='macOS-14-arm64-Python3.11', runner='macos-14', arch='arm64', python='3.11', llvm='16'),
    dict(platform='macOS-15-x86_64-Python3.11', runner='macos-15-intel', arch='x86_64', python='3.11', llvm='16'),
)
# 3.56.0 alone uses the currently hosted macOS 15 Apple Silicon image.
# Historical target/asset identities remain valid for their original version family.
MACOS_15_ARM64 = 'macOS-15-arm64-Python3.11'
MACOS_14_ARM64 = 'macOS-14-arm64-Python3.11'
OPENVSP_356_PLATFORMS = tuple(
    dict(p, platform=MACOS_15_ARM64, runner='macos-15') if p['platform'] == MACOS_14_ARM64 else p
    for p in PLATFORMS
)
# Public archive spellings follow https://openvsp.org/download.php (2026-10-19).
# Keep actual target OS/CPU/ABI and ZIP format; internal job IDs stay unchanged.
# Ubuntu ARM64 is a downstream target, not an official prebuilt distribution.
ARCHIVE_PLATFORMS = {
    'Ubuntu-24.04_amd64': 'Ubuntu-24.04_amd64',
    'Ubuntu-24.04_arm64-Python3.12': 'Ubuntu-24.04_arm64-Python3.12',
    'win64': 'win64-Python3.11',
    MACOS_14_ARM64: 'macos-14-ARM64-Python3.11',
    MACOS_15_ARM64: 'macos-15-ARM64-Python3.11',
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


def validate_inputs(source_sha, new_tag):
    if not re.fullmatch('[0-9a-f]{40}', source_sha):
        raise ValueError('source_sha must be an exact lowercase 40-character commit')
    match = TAG_RE.fullmatch(new_tag)
    if not match or match['version'] not in NATIVE_BASELINES:
        raise ValueError('new_tag must be a supported <version>-zh-CN.rc.<positive integer>')
    return match['version']


def platforms_for(version):
    if version not in NATIVE_BASELINES:
        raise ValueError('Unsupported native version family')
    return OPENVSP_356_PLATFORMS if version == '3.56.0' else PLATFORMS


def platform_for(version, platform):
    target = next((p for p in platforms_for(version) if p['platform'] == platform), None)
    if target is None:
        raise ValueError('Unsupported version family or native platform')
    return target


def asset_name(version, platform):
    platform_for(version, platform)
    return f'OpenVSP-{version}-{ARCHIVE_PLATFORMS[platform]}-zh-CN.zip'


def matrix(source_sha, new_tag):
    version = validate_inputs(source_sha, new_tag)
    return {'include': [dict(version=version, tag=new_tag, sha=source_sha, **p) for p in platforms_for(version)]}


def diagnostic_matrix(source_sha, new_tag, target=""):
    result = matrix(source_sha, new_tag)
    if not target:
        return result
    selected = [row for row in result["include"] if row["platform"] == target]
    if len(selected) != 1:
        raise ValueError("Diagnostic target must be one exact platform in the version family")
    return {"include": selected}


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
    baseline = NATIVE_BASELINES[version]
    subprocess.run(['git', '-C', str(source), 'merge-base', '--is-ancestor', baseline, source_sha], check=True)
    revision = family_revision(new_tag, version)
    previous = []
    # fetch-depth: 0 supplies all remote tags. Git cannot distinguish an unpublished
    # draft's tag, so conservatively include other RC tags in this build-time gate.
    # Promotion independently checks the currently published Release catalog.
    for tag in git('tag', '--list').splitlines():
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
    parser.add_argument('--diagnostic-platform', default='', help='One target only; never promotable as a release')
    args = parser.parse_args()
    source_sha, tag = os.environ['SOURCE_SHA'], os.environ['NEW_TAG']
    version = validate_source(args.source, source_sha, tag)
    result = diagnostic_matrix(source_sha, tag, args.diagnostic_platform)
    if output := os.environ.get('GITHUB_OUTPUT'):
        with open(output, 'a', encoding='utf-8') as f:
            f.write('matrix=' + json.dumps(result, separators=(',', ':')) + '\n')
            f.write('version=' + version + '\n')
    print(f'Validated {tag}: {len(result["include"])} native targets from {source_sha}; historical releases are untouched')
    if args.diagnostic_platform:
        print('Single-platform diagnosis only; assembly and publication are forbidden')


if __name__ == '__main__':
    main()
