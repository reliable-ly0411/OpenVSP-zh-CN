"""只用离线样本验证原生作业入口。模拟程序输出不作为任何候选的验收结果。"""
import json
import os
import shutil
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import native_gui as gui
from native_verify import BOUNDARY_MODEL_NAMES
from pair import pair, windows
import test_native_gui as fixtures
from test_native_pair import write_snapshot


class WindowsPairTests(unittest.TestCase):
    def test_family_sources_and_upload_paths(self):
        self.assertEqual(set(windows.OFFICIAL), set(gui.SCREENS))
        self.assertEqual(windows.official_source('3.56.0'), pair.PINS['win64']['official'])
        self.assertEqual(len({d for size, d in windows.OFFICIAL.values()}), 3)
        for version in windows.OFFICIAL:
            self.assertTrue(windows.official_source(version)['url'].endswith(
                '/windows/OpenVSP-' + version + '-win64-Python3.11.zip'))
        with self.assertRaises(ValueError):
            windows.official_source('3.58.0')
        workflow = (fixtures.ROOT / '.github/workflows/native-prerelease.yml').read_text()
        for name in ('names.vsp3', '*/*/stdout.txt', '*/*/stderr.txt', '*/*/record.json',
                     '*/*-images/*.png', '*/*-images/*.eps', '*/*-images/snap_manifest.txt'):
            self.assertIn('native-review/windows/' + name, workflow)

    def test_observation_boundaries(self):
        common = dict(command=['vsp.exe', pair.MODEL, '-snap', '67', '-snapdir', 'main'],
                      model=pair.MODEL, model_sha256='1' * 64, sidecar_sha256='2' * 64)
        ok = dict(common, state='observed', exit_code=0, image_inventory='complete')
        error = dict(common, state='exited', exit_code=3221226525, failure_kind='no_export_after_default_fea_message')
        self.assertEqual(windows.compare_case(ok, ok), 'both_exported')
        self.assertEqual(windows.compare_case(ok, error), 'regression')
        self.assertEqual(windows.compare_case(error, ok), 'localized_improved')
        for key in ('command', 'model', 'model_sha256', 'sidecar_sha256'):
            self.assertEqual(windows.compare_case(error, dict(error, **{key: 'other'})), 'mismatch')
        for state in ('OSError', 'TimeoutExpired', 'not_observed'):
            self.assertEqual(windows.compare_case(dict(error, state=state), ok), 'unobserved')
        self.assertEqual(windows.compare_case(dict(error, failure_kind='unknown'), ok), 'unconfirmed')
        for change in (dict(exit_code=2), dict(failure_kind=None), dict(state='incomplete')):
            self.assertEqual(windows.compare_case(error, dict(error, **change)), 'unconfirmed')

    @classmethod
    def setUpClass(cls):
        # 五平台离线样本只生成一次。每个反例隔离工作目录和原始记录。
        template = tempfile.TemporaryDirectory()
        cls.addClassCleanup(template.cleanup)
        cls.source = Path(template.name)
        cls.env, cls.target, report, _ = fixtures.NativeGuiTests().fixture(cls.source, 'win64')
        archive = cls.source / 'deliverables' / report['archive']
        with zipfile.ZipFile(archive, 'a') as z:
            for name in (pair.MODEL, pair.FOIL):
                z.writestr(archive.stem + '/Official_Examples/vspaero_ex/Swept_Wing_API/' + name, name)
        report.update(bytes=archive.stat().st_size, sha256=gui.digest(archive))
        path = archive.parent / 'verification.json'
        path.write_text(json.dumps(report))
        cls.env['NATIVE_REPORT_SHA256'] = gui.digest(path)

    def exercise(self, problem=None):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        for directory in ('deliverables', 'source', 'gui-input'):
            shutil.copytree(self.source / directory, root / directory)
        path = root / 'deliverables/verification.json'
        report = json.loads(path.read_text())
        version, tag = report['version'], report['tag']
        archive = path.parent / report['archive']
        model = root / 'gui-input' / gui.BOUNDARY_MODEL_FILENAME
        op = windows.official_source(version)
        original = root / op['name']
        with zipfile.ZipFile(original, 'w') as z:
            z.writestr(op['root'] + '/CHANGELOG.md', f'# [OpenVSP {version}]')
        pin = (original.stat().st_size, gui.digest(original))
        if problem == 'zip':
            original.write_bytes(b'wrong')

        def run(cmd, *, cwd, stdout, stderr, **kwargs):
            local = archive.stem in cmd[0].parts
            self.assertEqual(cwd, root / 'review-work/case')
            self.assertEqual((cwd / pair.NAMES).read_bytes(), model.read_bytes())
            self.assertEqual((cwd / 'names.vsp3').read_bytes(), model.read_bytes())
            self.assertEqual((cwd / pair.FOIL).read_text(), pair.FOIL)
            if cmd[1] == '-help':
                stdout.write(f'          Vehicle Sketch Pad {version}\n'.encode())
                if local:
                    stdout.write(f'OpenVSP 简体中文 {tag}\n用法：vsp [file]\n'.encode())
                return subprocess.CompletedProcess(cmd, 0)
            if cmd[1] == '-script':
                names = list(BOUNDARY_MODEL_NAMES)
                if problem == 'official-loss' and not local or problem == 'local-loss' and local:
                    names[13] = names[0]
                if local and problem == 'clean':
                    names[0], names[1] = names[1], names[0]
                for name in names:
                    stdout.write(f' @@NAME|{name}|END \r\n'.encode())
                if local and problem == 'names-error':
                    stdout.write(b'could not parse XML document\r\n')
                if problem != 'missing':
                    stdout.write(b' @@DONE \r\n')
                return subprocess.CompletedProcess(cmd, 0)
            if cmd[-1] == 'tree':
                self.assertEqual(cmd[1], str(pair.NAMES))
                name = cmd[1].encode('ascii', 'replace')
                prompt = '无法读取 ' if local and problem != 'english' else 'Could not read '
                stdout.write(prompt.encode() + name + b'\r\n')
                warning = b'I/O warning : failed to load "' + name + b'": No such file or directory\r\n'
                stderr.write(warning + b'could not parse XML document\r\n')
                return subprocess.CompletedProcess(cmd, 2)
            self.assertEqual(cmd[1], pair.MODEL)
            if cmd[-1] == 'main' and (problem in ('clean', 'both-error', 'original-error')
                                     or problem == 'improved-error' and local):
                write_snapshot(cwd / 'main', 'Main', 400, 600)
                stdout.write(('已导出主窗口\n' if local else 'Wrote 2 files to main\n').encode())
                stdout.write(('无错误，无警告\n' if local else '0 errors, 0 warnings\n').encode())
                if local and problem in ('both-error', 'improved-error'):
                    stderr.write('无法读取 TR1208.vsp3\r\n'.encode())
                if not local and problem == 'original-error':
                    stderr.write(b'Could not read TR1208.vsp3\r\n')
                return subprocess.CompletedProcess(cmd, 0)
            if problem == 'empty':
                return subprocess.CompletedProcess(cmd, 3221226525)
            count = 4 if local and problem == 'different' else 3
            stdout.write(f'Discarding {count} unused default FEA properties.\r\n'.encode())
            if local and problem == 'extra':
                stderr.write(b'additional problem')
            if local and problem == 'partial':
                (cwd / cmd[-1] / 'snap_manifest.txt').write_bytes(b'partial')
            return subprocess.CompletedProcess(cmd, 3221226525)

        with patch.dict(os.environ, self.env), patch.object(gui, 'host_target', return_value=self.target), \
                patch.dict(windows.OFFICIAL, {version: pin}), patch.object(gui.platform, 'platform', return_value='fixture'), \
                patch.object(pair, 'download_official', return_value=original), \
                patch.object(subprocess, 'run', side_effect=run) as launch:
            if problem in (None, 'official-loss', 'clean'):
                gui.review_job(root)
            else:
                with self.assertRaisesRegex(ValueError, 'ZIP mismatch|Unresolved Windows'):
                    gui.review_job(root)
            self.assertEqual(launch.call_count, 0 if problem == 'zip' else 10)
        status = json.loads((root / 'native-review/status.json').read_bytes())
        self.assertEqual(status['manual_visual_review'], 'pending')
        self.assertEqual(status['outputs']['windows/names.vsp3'], gui.digest(model))
        self.assertEqual(gui.digest(path), self.env['NATIVE_REPORT_SHA256'])
        self.assertTrue(status['zip_unchanged'])
        return status

    def test_same_job_model_shared_windows_errors_and_name_readback(self):
        result = self.exercise()
        self.assertEqual(result['phase'], 'compared')
        self.assertEqual(result['name_display'], 'not_observed')
        self.assertEqual(result['verdicts']['read-names'], 'both_preserved')
        for label in ('main', 'wing', 'tree'):
            self.assertEqual(result['verdicts'][label], 'shared_failure')
            for side, checks in result['sides'].items():
                self.assertFalse(checks[label]['passed'])
                self.assertIn(f'windows/{side}/{label}/record.json', result['outputs'])
                self.assertEqual(checks['tree']['model_sha256'], result['verified_model_sha256'])
                self.assertNotEqual(checks['tree']['model_sha256'], result['wing_input_sha256'])
        self.assertEqual(self.exercise('official-loss')['verdicts']['read-names'], 'localized_improved')

    def test_reject_uncertain_unequal_and_wrong_evidence(self):
        result = self.exercise('english')
        self.assertEqual(result['verdicts']['tree'], 'regression')
        self.assertEqual(result['sides']['localized']['tree']['read_prompt'], 'en')
        for problem in ('zip', 'extra', 'empty', 'partial', 'missing', 'local-loss', 'different'):
            with self.subTest(problem=problem):
                result = self.exercise(problem)
                self.assertEqual(result['comparison'], 'unconfirmed')
                if problem not in ('zip', 'missing', 'local-loss'):
                    self.assertEqual(result['verdicts']['main'], 'unconfirmed')
                if problem == 'local-loss':
                    self.assertEqual(result['verdicts']['read-names'], 'regression')

    def test_zero_exit_and_complete_outputs_do_not_hide_diagnostics(self):
        clean = self.exercise('clean')
        self.assertEqual(clean['verdicts']['main'], 'both_exported')
        self.assertEqual(clean['verdicts']['read-names'], 'both_preserved')
        self.assertTrue(clean['sides']['localized']['read-names']['name_order_changed'])
        for problem in ('names-error', 'both-error', 'improved-error', 'original-error'):
            with self.subTest(problem=problem):
                result = self.exercise(problem)
                self.assertEqual(result['comparison'], 'unconfirmed')
                label = 'read-names' if problem == 'names-error' else 'main'
                side = 'official' if problem == 'original-error' else 'localized'
                row = result['sides'][side][label]
                self.assertEqual((row['exit_code'], row['state'], row['passed']), (0, 'incomplete', False))
                self.assertIn(result['verdicts'][label], ('unconfirmed', 'unobserved', 'regression'))
                stream = row['diagnostic']['stream']
                self.assertEqual(result['outputs'][f'windows/{side}/{label}/{stream}'], row['files'][stream])
                if label == 'read-names':
                    self.assertTrue(row['names_match'])
                else:
                    self.assertEqual(row['image_inventory'], 'complete')
                    self.assertIn(f'windows/{side}/main-images/Main.png', result['outputs'])
