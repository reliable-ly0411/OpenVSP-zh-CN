"""3.57.x 只读来源与合成 ZIP 回归，不运行包中程序或修改 Git 引用。"""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import backfill_package
import check_localization_release as guard
import native_verify


ROOT = Path(__file__).resolve().parents[1]
# 当前包以源码版本和候选号为准。历史包另用各自版本的元数据和发布说明。
VERSION = guard.read_version()
TAG = guard.localized_identity(VERSION, (ROOT / 'src/gui_and_draw/MainVSPScreen.cpp').read_text(encoding='utf-8'))
TAG_PREFIX, REVISION = TAG.rsplit('.', 1)
WRONG_TAG = f'{TAG_PREFIX}.{int(REVISION) + 1}'
CPACK = f'OpenVSP-{TAG}-Linux-x86_64'
HISTORICAL = f'OpenVSP-{TAG}-Ubuntu-24.04_amd64'
DOWNLOAD = f'OpenVSP-{VERSION}-Ubuntu-24.04_amd64-zh-CN'


class Package357Tests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.stage = Path(temporary.name)

    def test_official_target_and_five_models(self):
        for reviewed in ('3.57.0', '3.57.1'):
            self.assertIn(reviewed, guard.PACKAGE_357_VERSIONS)
            self.assertIn(reviewed, native_verify.TAGGED_PACKAGE_VERSIONS)
            self.assertIn(reviewed, guard.AIRSHOW_VERSIONS)
        self.assertIn(VERSION, guard.PACKAGE_357_VERSIONS)
        self.assertEqual(json.loads((ROOT / '.github/upstream.json').read_text(encoding='utf-8'))['version'], VERSION)
        self.assertIn(VERSION, guard.AIRSHOW_VERSIONS)
        guard.check_stock_window_resources(ROOT, VERSION)
        guard.check_source_models(ROOT / 'examples/Complete_Aircraft')

    def test_extra_aircraft_rejected_even_if_listed_by_source(self):
        data, entries = self.package_files()
        extra = 'Complete_Aircraft/extra.vsp3'
        with zipfile.ZipFile(self.stage / 'extra.zip', 'w') as archive:
            for name, content in entries.items():
                archive.writestr(CPACK + '/' + name, content)
            archive.writestr(CPACK + '/Official_Examples/' + extra, b'not reviewed')
            with self.assertRaisesRegex(ValueError, 'five reviewed Airshow'):
                backfill_package.check_packaged_models(archive, VERSION, [*data, 'examples/' + extra])

    def test_native_root_checks_rc_before_platform_rename(self):
        root = self.stage / CPACK
        root.mkdir()
        with self.assertRaisesRegex(ValueError, 'requested tag'):
            native_verify.staged_root(self.stage, VERSION, WRONG_TAG, 'Ubuntu-24.04_amd64')
        self.assertTrue(root.is_dir())
        final = native_verify.staged_root(self.stage, VERSION, TAG, 'Ubuntu-24.04_amd64')
        self.assertEqual(final, self.stage / DOWNLOAD)
        self.assertTrue(final.is_dir())

    def test_openaxis_notices_follow_platform_and_optional_sdk(self):
        for windows in (False, True):
            with self.subTest(windows=windows), zipfile.ZipFile(self.stage / 'test.zip', 'w') as archive:
                archive.writestr('pkg/vsp.exe' if windows else 'pkg/vsp', b'placeholder')
                self.assertIn('licenses/dejavu/LICENSE', backfill_package.graphics_notices(archive, 'pkg/', VERSION))
                archive.writestr('pkg/licenses/openaxis/LICENSE', b'notice')
                with self.assertRaisesRegex(ValueError, 'LEGAL.md'):
                    backfill_package.graphics_notices(archive, 'pkg/', VERSION)
                for name in ('openaxis/LEGAL.md', 'ixwebsocket/LICENSE.txt', 'nlohmann_json/LICENSE.MIT'):
                    archive.writestr('pkg/licenses/' + name, b'notice')
                if not windows:
                    with self.assertRaisesRegex(ValueError, 'libressl'):
                        backfill_package.graphics_notices(archive, 'pkg/', VERSION)
                    archive.writestr('pkg/licenses/libressl/COPYING', b'notice')
                backfill_package.graphics_notices(archive, 'pkg/', VERSION)

    def package_files(self, version=VERSION):
        # 用真实示例与许可字节，模拟只读 Git 输出，不要求创建测试提交。
        data = {name: b'fixture' for name in ('AGENTS.md', 'README.md', 'README_zh-CN.md', 'LICENSE',
                'CHANGELOG.md', 'vspIcon.png', 'src/help/github-pandoc.css', 'src/help/vsp_help')}
        data['README_zh-CN.md'] = f'当前汉化版本：`{TAG}`'.encode()
        data['.github/upstream.json'] = json.dumps({'version': version}).encode()
        for name in ('THIRD_PARTY_NOTICES.md', 'src/external/dejavu/LICENSE',
                     f'docs/upstream-release-notes/{version}.md', 'examples/README_zh-CN.md',
                     'examples/Complete_Aircraft/SOURCES_AND_LICENSES.md',
                     'examples/data/manual_fig7.mdc', 'examples/scripts/python/datcom2vsp.py',
                     'examples/scripts/python/VnV/TestInterference.vsp3'):
            data[name] = (ROOT / name).read_bytes()
        for name in guard.AIRSHOW_356_MODELS:
            path = 'examples/Complete_Aircraft/' + name
            data[path] = (ROOT / path).read_bytes()
        entries = {name: b'placeholder' for name in ('vsp', 'vspscript', 'vspaero', 'vspviewer', 'vsploads')}
        for path, content in data.items():
            if path.startswith('.github/'):
                continue
            if path.startswith('examples/scripts/'):
                entries[path.removeprefix('examples/')] = content
            destination = path.replace('examples/', 'Official_Examples/').replace('src/help/', 'help/')
            entries[destination.replace('src/external/', 'licenses/')] = content
        return data, entries

    def test_example_layout_license_and_release_notes_by_version(self):
        for version in guard.PACKAGE_357_VERSIONS:
            with self.subTest(version=version):
                self.check_package_bytes(version)

    def check_package_bytes(self, version):
        data, entries = self.package_files(version)

        def git(command):
            if command[3] == 'ls-tree':
                return '\0'.join(data).encode()
            return data[command[-1].removeprefix('HEAD:')]

        tag = TAG if version == VERSION else version + '-zh-CN.rc.1'
        download = f'OpenVSP-{tag}-Ubuntu-24.04_amd64'
        archive = self.stage / (download + '.zip')
        notes = f'docs/upstream-release-notes/{version}.md'
        with patch.object(backfill_package.subprocess, 'check_output', side_effect=git):
            for changed in (None, 'scripts/python/datcom2vsp.py', 'scripts/python/VnV/TestInterference.vsp3',
                            'Official_Examples/data/manual_fig7.mdc', 'licenses/dejavu/LICENSE', notes):
                with self.subTest(changed=changed):
                    with zipfile.ZipFile(archive, 'w') as package:
                        for destination, content in entries.items():
                            package.writestr(download + '/' + destination,
                                             b'altered' if destination == changed else content)
                    if changed:
                        with self.assertRaisesRegex(ValueError, 'Package differs'):
                            backfill_package.verify(archive, self.stage, runtime_resources=True)
                    else:
                        self.assertEqual(backfill_package.verify(archive, self.stage, runtime_resources=True),
                                         len(entries) - 5)

            # 即便源码和 ZIP 同时遗漏本版说明，也不能让其余版本的说明代替。
            other = next(v for v in guard.PACKAGE_357_VERSIONS if v != version)
            other_notes = f'docs/upstream-release-notes/{other}.md'
            del data[notes], entries[notes]
            entries[other_notes] = data[other_notes] = (ROOT / other_notes).read_bytes()
            with zipfile.ZipFile(archive, 'w') as package:
                for destination, content in entries.items():
                    package.writestr(download + '/' + destination, content)
            with self.assertRaisesRegex(ValueError, 'Missing package source: ' + notes):
                backfill_package.verify(archive, self.stage, runtime_resources=True)

    def test_local_checker_accepts_both_platform_names_but_not_a_wrong_rc_or_license(self):
        data, entries = self.package_files()
        for name in ('src/CMakeLists.txt', 'src/cmake/VSP_Version.cmake', 'src/vsp/main.h.in',
                     'src/gui_and_draw/MainVSPScreen.cpp', 'scripts/check_localization_release.py',
                     'scripts/native_plan.py', 'scripts/backfill_plan.py', 'scripts/upstream_release_notes.py',
                     'scripts/backfill_package.py', 'scripts/check_localized_package.py'):
            target = self.stage / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, target)
        for name, content in data.items():
            target = self.stage / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        other = next(v for v in guard.PACKAGE_357_VERSIONS if v != VERSION)
        for prefix, error in ((CPACK, None), (HISTORICAL, None), (DOWNLOAD, None),
                              (DOWNLOAD.replace('amd64', 'wrong'), 'Package root'),
                              (CPACK.replace(TAG, WRONG_TAG), 'Package root'),
                              (DOWNLOAD.replace(VERSION, other), 'Package root'),
                              (CPACK, 'Missing or changed license')):
            with self.subTest(prefix=prefix, error=error):
                archive = self.stage / (prefix + '.zip')
                with zipfile.ZipFile(archive, 'w') as package:
                    for path, content in entries.items():
                        if error == 'Missing or changed license' and path == 'licenses/dejavu/LICENSE':
                            continue
                        package.writestr(prefix + '/' + path, content)
                result = subprocess.run([sys.executable, '-B', 'scripts/check_localized_package.py', str(archive)],
                                        cwd=self.stage, text=True, capture_output=True)
                if error:
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(error, result.stderr)
                else:
                    self.assertEqual(result.returncode, 0, result.stderr)
