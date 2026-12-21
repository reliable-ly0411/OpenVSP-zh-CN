#!/usr/bin/env python3
"""Verify Windows checkout handling without weakening model or binary comparisons."""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import warnings
import zipfile

from backfill_package import verify
from check_localization_release import AIRSHOW_356_MODELS


CHECKER = Path(__file__).with_name('check_localized_package.py')


class PackageCheckoutTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / 'scripts').mkdir()
        for script in (CHECKER, CHECKER.with_name('backfill_package.py'), CHECKER.with_name('check_localization_release.py')):
            shutil.copyfile(script, self.root / 'scripts' / script.name)
        (self.root / 'src/cmake').mkdir(parents=True)
        self.version = self.root / 'src/cmake/VSP_Version.cmake'
        self.version.write_text('SET( VSPVER_MAJOR 3 )\nSET( VSPVER_MINOR 55 )\nSET( VSPVER_PATCH 0 )\n')
        self.files = {name: b'text\nsecond line\n' for name in ('README.md', 'README_zh-CN.md', 'AGENTS.md', 'LICENSE', 'CHANGELOG.md', 'THIRD_PARTY_NOTICES.md')}
        self.files.update({
            '.gitattributes': b'* text=auto\n*.vsp3 -text\n',
            'vspIcon.png': b'\x89PNG\x00\r\n binary',
            'examples/model.vsp3': b'<model>\nkeep original bytes\n</model>\n',
            'examples/readme.txt': b'example\n',
            'examples/CustomScripts/Cone.vsppart': b'void Init() {}\n',
            'examples/textures/test.png': b'\x89PNG\x00\r\ntexture',
            'examples/airfoil/test.af': b'0.0 1.0\n',
            'docs/status.md': b'# Coverage\nNot a complete GUI acceptance.\n',
            'docs/evidence/details.json': b'{"complete": false}\n',
            'src/help/vsp_help': b'marker\n',
            'src/help/github-pandoc.css': b'body {}\n',
            'src/help/images/nested/test.png': b'\x89PNG\x00\r\nimage',
            'src/help/html/index.html': b'<html>\nhelp\n</html>\n',
        })
        for name, data in self.files.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        self.git('init', '-b', 'main')
        self.git('config', 'user.name', 'Package test')
        self.git('config', 'user.email', 'package@example.invalid')
        self.git('add', '.')
        self.git('commit', '-m', 'source')

    def git(self, *args):
        return subprocess.run(['git', '-C', str(self.root), *args], capture_output=True, check=True).stdout

    def archive(self, changed=None, windows=True):
        changed = changed or {}
        archive = self.root / ('Windows.zip' if windows else 'Linux.zip')
        with zipfile.ZipFile(archive, 'w') as z:
            for executable in ('vsp', 'vspscript', 'vspaero', 'vspviewer', 'vsploads'):
                z.writestr('OpenVSP/' + executable + ('.exe' if windows else ''), b'executable')
            for name in self.files:
                if name == '.gitattributes':
                    continue
                if name in changed and changed[name] is None:
                    continue
                if windows:
                    data = self.git('-c', 'core.autocrlf=true', '-c', 'core.eol=crlf',
                                    'cat-file', '--filters', 'HEAD:' + name)
                else:
                    data = self.git('show', 'HEAD:' + name)
                data = changed.get(name, data)
                target = name.replace('examples/', 'Official_Examples/').replace('src/help/html/', 'help/').removeprefix('src/')
                z.writestr('OpenVSP/' + target, data)
                if name.startswith(('examples/CustomScripts/', 'examples/textures/', 'examples/airfoil/')):
                    z.writestr('OpenVSP/' + name.removeprefix('examples/'), data)
        return archive

    def check(self, changed=None, windows=True):
        return self.check_archive(self.archive(changed), windows)

    def check_archive(self, archive, windows=True):
        args = [sys.executable, str(self.root / 'scripts/check_localized_package.py')]
        if windows:
            args.append('--windows-checkout')
        args.append(str(archive))
        return subprocess.run(args, cwd=self.root, text=True, capture_output=True)

    def add_airshow_models(self):
        self.version.write_text(self.version.read_text().replace('MINOR 55', 'MINOR 56'))
        (self.root / '.github').mkdir()
        (self.root / '.github/upstream.json').write_text('{"version":"3.56.0"}\n')
        # 五份模型使用已审核字节，其他文件和可执行程序均为合成占位内容。
        for model in AIRSHOW_356_MODELS:
            path = 'examples/Complete_Aircraft/' + model
            self.files[path] = (CHECKER.parents[1] / path).read_bytes()
        self.files['examples/airfoil/prop.vsp3'] = b'upstream example\n'
        for name, data in self.files.items():
            if name.endswith('.vsp3'):
                path = self.root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
        python_model = self.root / 'src/python_api/packages/CHARM/prop.vsp3'
        python_model.parent.mkdir(parents=True)
        python_model.write_bytes(b'python example\n')
        self.git('add', '.')
        self.git('commit', '-m', 'five reviewed models and upstream examples')

    def assert_model_rejected(self, archive, reason):
        with self.assertRaisesRegex(ValueError, reason):
            verify(archive, self.root, runtime_resources=True)
        result = self.check_archive(archive)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(reason, result.stderr)

    def test_five_airshow_models_and_upstream_examples(self):
        self.add_airshow_models()
        for windows in (False, True):
            with self.subTest(windows=windows):
                archive = self.archive(windows=windows)
                with zipfile.ZipFile(archive, 'a') as package:
                    package.writestr('OpenVSP/python/CHARM/prop.vsp3', b'python example\n')
                self.assertGreater(verify(archive, self.root, runtime_resources=True), 20)
                result = self.check_archive(archive, windows)
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_extra_airshow_models_and_copies(self):
        self.add_airshow_models()
        model = next(iter(AIRSHOW_356_MODELS))
        directory = 'Official_Examples/Complete_Aircraft/'
        for destination, reason in (
            (directory + model, 'Duplicate archive entries'),
            (directory + 'Community_F-A-18C_Hornet.vsp3', 'five reviewed Airshow'),
            (directory + 'nested/' + model, 'Additional or duplicate Airshow'),
            ('airfoil/' + model, 'Unexpected packaged model'),
            ('Official_Examples/other.VSP3', 'Unexpected packaged model'),
        ):
            with self.subTest(destination=destination):
                archive = self.archive()
                with zipfile.ZipFile(archive, 'a') as package, warnings.catch_warnings():
                    warnings.filterwarnings('ignore', message='Duplicate name:', category=UserWarning)
                    package.writestr('OpenVSP/' + destination, self.files['examples/Complete_Aircraft/' + model])
                self.assert_model_rejected(archive, reason)

    def test_missing_or_changed_airshow_even_if_source_matches(self):
        self.add_airshow_models()
        name = 'examples/Complete_Aircraft/' + next(iter(AIRSHOW_356_MODELS))
        self.assert_model_rejected(self.archive({name: None}), 'five reviewed Airshow')
        (self.root / name).write_bytes(b'changed in both source and package\n')
        self.git('commit', '-am', 'fixture with changed model')
        # 回填必须从提交选择版本，工作树改动不应关闭这项检查。
        (self.root / '.github/upstream.json').write_text('{"version":"3.55.0"}\n')
        self.assert_model_rejected(self.archive(), 'Airshow model bytes differ')

    def test_same_model_in_another_source_directory_is_not_an_upstream_example(self):
        self.add_airshow_models()
        model = next(iter(AIRSHOW_356_MODELS))
        name = 'examples/airfoil/' + model
        self.files[name] = self.files['examples/Complete_Aircraft/' + model]
        (self.root / name).write_bytes(self.files[name])
        self.git('add', name)
        self.git('commit', '-m', 'fixture with misplaced duplicate model')
        self.assert_model_rejected(self.archive(), 'Unexpected packaged model')

    def test_windows_text_checkout_is_accepted(self):
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_default_comparison_stays_byte_exact(self):
        result = self.check(windows=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('README.md', result.stderr)

    def test_model_line_endings_are_not_normalized(self):
        result = self.check({'examples/model.vsp3': self.files['examples/model.vsp3'].replace(b'\n', b'\r\n')})
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Packaged example differs', result.stderr)

    def test_binary_line_endings_are_not_normalized(self):
        result = self.check({'vspIcon.png': self.files['vspIcon.png'].replace(b'\r\n', b'\n')})
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('vspIcon.png', result.stderr)

    def test_missing_runtime_resource_fails_even_with_examples_copy(self):
        original = self.archive()
        stripped = self.root / 'missing-resources.zip'
        with zipfile.ZipFile(original) as source, zipfile.ZipFile(stripped, 'w') as target:
            for info in source.infolist():
                if '/CustomScripts/' in info.filename and '/Official_Examples/' not in info.filename:
                    continue
                target.writestr(info, source.read(info.filename))
        result = subprocess.run([sys.executable, str(self.root / 'scripts/check_localized_package.py'),
                                 '--windows-checkout', str(stripped)], text=True, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('runtime resource', result.stderr)

    def test_help_resource_mutation_is_rejected(self):
        for name in self.files:
            if name.startswith('src/help/'):
                with self.subTest(name=name):
                    result = self.check({name: b'changed'})
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn('Packaged help differs', result.stderr)

    def test_notice_mutation_is_rejected(self):
        result = self.check({'THIRD_PARTY_NOTICES.md': b'changed notice\r\n'})
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('THIRD_PARTY_NOTICES.md', result.stderr)

    def test_nested_document_mutation_is_rejected(self):
        result = self.check({'docs/evidence/details.json': b'{}\r\n'})
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('docs/evidence/details.json', result.stderr)

    def test_missing_document_is_rejected(self):
        for name in ('CHANGELOG.md', 'THIRD_PARTY_NOTICES.md', 'docs/status.md', 'docs/evidence/details.json'):
            with self.subTest(name=name):
                result = self.check({name: None})
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(name, result.stderr)


if __name__ == '__main__':
    unittest.main()
