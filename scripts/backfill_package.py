#!/usr/bin/env python3
"""Check a native ZIP against Git bytes at the historical source checkout."""
import json
from pathlib import Path, PurePosixPath
import subprocess
import sys
import zipfile

from check_localization_release import (AIRSHOW_356_MODELS, AIRSHOW_VERSIONS, PACKAGE_357_VERSIONS,
                                        check_archive_models, package_357_sources)


RUNTIME_DIRS = ('airfoil', 'CustomScripts', 'scripts', 'textures', 'vspaero_ex', 'CCE', 'matlab')


def check_packaged_models(archive, version, source_names):
    # 旧标签继续按各自提交核对八份模型，不能套用新版清单。
    if version not in AIRSHOW_VERSIONS:
        return
    check_archive_models(archive)
    # 附加整机只能安装一次。其余 .vsp3 必须对应上游示例、运行资源或 Python 包。
    allowed = set()
    reviewed = {name.casefold() for name in AIRSHOW_356_MODELS}
    for name in source_names:
        if not name.lower().endswith('.vsp3'):
            continue
        if PurePosixPath(name).name.casefold() in reviewed and not name.startswith('examples/Complete_Aircraft/'):
            continue
        if name.startswith('examples/'):
            relative = name.removeprefix('examples/')
            allowed.add('Official_Examples/' + relative)
            if relative.split('/')[0] in RUNTIME_DIRS:
                allowed.add(relative)
        elif name.startswith('src/python_api/packages/'):
            allowed.add('python/' + name.removeprefix('src/python_api/packages/'))
    for entry in archive.namelist():
        if entry.lower().endswith('.vsp3') and entry.partition('/')[2] not in allowed:
            raise ValueError('Unexpected packaged model: ' + entry)


def graphics_notices(archive, prefix, version):
    """核对可选 SDK 通知是否齐备，返回需与源码逐字节比对的字体许可。"""
    if version not in PACKAGE_357_VERSIONS:
        return {}
    # OpenAxis 可关闭。出现任一相关许可时，要求该平台的全套声明。
    required = ['openaxis/LICENSE', 'openaxis/LEGAL.md', 'ixwebsocket/LICENSE.txt',
                'nlohmann_json/LICENSE.MIT']
    if prefix + 'vsp.exe' not in archive.namelist():
        required.append('libressl/COPYING')
    base = prefix + 'licenses/'
    notices = {info.filename.removeprefix(base): info.file_size for info in archive.infolist()
               if info.filename.startswith(base)}
    if any(name in notices for name in required):
        for name in required:
            if not notices.get(name):
                raise ValueError('Missing or empty OpenAxis notice: ' + name)
    return {'licenses/dejavu/LICENSE': 'src/external/dejavu/LICENSE'}


def verify(archive_path, source, runtime_resources=False):
    tracked = subprocess.check_output(
        ['git', '-C', str(source), 'ls-tree', '-rz', '--name-only', 'HEAD']).decode().split('\0')
    expected = {}
    for name in ('README.md', 'README_zh-CN.md', 'AGENTS.md', 'LICENSE', 'CHANGELOG.md', 'vspIcon.png'):
        expected[name] = name
    for name in ('AI_LOCALIZATION_HANDOFF.md', 'LOCALIZATION_CHANGELOG.md'):
        if name in tracked:
            expected[name] = name
    # Old immutable source tags did not promise the evidence document tree.
    # New notices opt the corresponding source revision into the complete docs
    # requirement; do not retroactively reject or alter historical packages.
    if 'THIRD_PARTY_NOTICES.md' in tracked:
        expected['THIRD_PARTY_NOTICES.md'] = 'THIRD_PARTY_NOTICES.md'
        expected.update({name: name for name in tracked if name.startswith('docs/')})
    for name in tracked:
        if name.startswith('examples/'):
            expected['Official_Examples/' + name.removeprefix('examples/')] = name
            relative = name.removeprefix('examples/')
            if runtime_resources and relative.split('/')[0] in RUNTIME_DIRS:
                expected[relative] = name
        if name.startswith('src/help/images/'):
            expected[name.removeprefix('src/')] = name
        if name.startswith('src/help/html/') and name.endswith('.html'):
            expected['help/' + Path(name).name] = name
    expected.update({'help/vsp_help': 'src/help/vsp_help',
                     'help/github-pandoc.css': 'src/help/github-pandoc.css'})
    with zipfile.ZipFile(archive_path) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise ValueError('Duplicate archive entries')
        for name in names:
            path = PurePosixPath(name)
            if path.is_absolute() or '..' in path.parts or '\\' in name:
                raise ValueError('Unsafe archive entry')
        roots = {n.split('/')[0] for n in names}
        if len(roots) != 1:
            raise ValueError('Expected one package root')
        prefix = roots.pop() + '/'
        # 工具检出与待核对标签可属于不同版本，按标签提交中的基线选取清单。
        if '.github/upstream.json' in tracked:
            metadata = subprocess.check_output(['git', '-C', str(source), 'show', 'HEAD:.github/upstream.json'])
            version = json.loads(metadata)['version']
            if version in PACKAGE_357_VERSIONS:
                missing = set(package_357_sources(version)).difference(tracked)
                if missing:
                    raise ValueError('Missing package source: ' + ', '.join(sorted(missing)))
            check_packaged_models(archive, version, tracked)
            expected.update(graphics_notices(archive, prefix, version))
        windows = prefix + 'vsp.exe' in names
        for program in ('vsp', 'vspscript', 'vspaero', 'vspviewer', 'vsploads'):
            if prefix + program + ('.exe' if windows else '') not in names:
                raise ValueError(f'Missing executable: {program}')
        for destination, original in expected.items():
            command = ['git', '-C', str(source)]
            command += (['-c', 'core.autocrlf=true', '-c', 'core.eol=crlf', 'cat-file', '--filters', 'HEAD:' + original]
                        if windows else ['show', 'HEAD:' + original])
            data = subprocess.check_output(command)
            if archive.read(prefix + destination) != data:
                raise ValueError(f'Package differs from immutable source: {destination}')
        if archive.testzip():
            raise ValueError('Invalid ZIP CRC')
    return len(expected)

if __name__ == '__main__':
    count = verify(Path(sys.argv[1]), Path(sys.argv[2]))
    print(f'Immutable source files verified: {count}')
