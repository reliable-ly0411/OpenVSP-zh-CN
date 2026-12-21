"""3.57.0 只读来源与合成 ZIP 回归，不运行包中程序或修改 Git 引用。"""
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
VERSION = '3.57.0'
TAG = guard.localized_identity(VERSION, (ROOT / 'src/gui_and_draw/MainVSPScreen.cpp').read_text(encoding='utf-8'))
CPACK = f'OpenVSP-{TAG}-Linux-x86_64'
HISTORICAL = f'OpenVSP-{TAG}-Ubuntu-24.04_amd64'
DOWNLOAD = f'OpenVSP-{VERSION}-Ubuntu-24.04_amd64-zh-CN'


class Package357Tests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.stage = Path(temporary.name)

    def test_official_target_and_five_models(self):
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
            native_verify.staged_root(self.stage, VERSION, TAG + '1', 'Ubuntu-24.04_amd64')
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

    def package_files(self):
        # 用真实示例与许可字节，模拟只读 Git 输出，不要求创建测试提交。
        data = {name: b'fixture' for name in ('AGENTS.md', 'README.md', 'README_zh-CN.md', 'LICENSE',
                'CHANGELOG.md', 'vspIcon.png', 'src/help/github-pandoc.css', 'src/help/vsp_help')}
        data['README_zh-CN.md'] = f'当前汉化版本：`{TAG}`'.encode()
        data['.github/upstream.json'] = b'{"version":"3.57.0"}'
        for name in ('THIRD_PARTY_NOTICES.md', 'src/external/dejavu/LICENSE',
                     'docs/upstream-release-notes/3.57.0.md', 'examples/README_zh-CN.md',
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

    def test_current_example_layout_and_license_bytes(self):
        data, entries = self.package_files()
        def git(command):
            if command[3] == 'ls-tree':
                return '\0'.join(data).encode()
            return data[command[-1].removeprefix('HEAD:')]

        archive = self.stage / (DOWNLOAD + '.zip')
        with patch.object(backfill_package.subprocess, 'check_output', side_effect=git):
            for changed in (None, 'scripts/python/datcom2vsp.py', 'scripts/python/VnV/TestInterference.vsp3',
                            'Official_Examples/data/manual_fig7.mdc', 'licenses/dejavu/LICENSE',
                            'docs/upstream-release-notes/3.57.0.md'):
                with self.subTest(changed=changed):
                    with zipfile.ZipFile(archive, 'w') as package:
                        for destination, content in entries.items():
                            package.writestr(DOWNLOAD + '/' + destination,
                                             b'altered' if destination == changed else content)
                    if changed:
                        with self.assertRaisesRegex(ValueError, 'Package differs'):
                            backfill_package.verify(archive, self.stage, runtime_resources=True)
                    else:
                        self.assertEqual(backfill_package.verify(archive, self.stage, runtime_resources=True),
                                         len(entries) - 5)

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
        for prefix, error in ((CPACK, None), (HISTORICAL, None), (DOWNLOAD, None),
                              (DOWNLOAD.replace('amd64', 'wrong'), 'Package root'),
                              (CPACK.replace(TAG, TAG + '1'), 'Package root'),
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
