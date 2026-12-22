"""测试只读样本及错误路径。无联网、启动应用、审批或重放操作。"""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import struct
import subprocess
import unittest
from unittest.mock import patch

from pair import pair


def raw_markers():
    lines = ['@@VERSION|OpenVSP 3.56.0']
    for item in ['open', 'reopen', 'special']:
        lines.extend(['@@COUNT|' + item + '|1', '@@NAME|' + item + '|WingGeom|END'])
    return ('\r\n'.join(lines) + '\r\n@@DONE\r\n').encode()


def write_snapshot(folder, stem, width, height):
    png = (b'\x89PNG\r\n\x1a\n\0\0\0\rIHDR' + struct.pack('>II', width, height)
           + b'\0\0\0\0IEND\xae\x42\x60\x82')
    (folder / (stem + '.png')).write_bytes(png)
    (folder / (stem + '.eps')).write_bytes(b'%!PS-Adobe test output')
    (folder / 'snap_manifest.txt').write_text(
        ''.join(f'{stem}.{ext}\t{width}\t{height}\n' for ext in ('png', 'eps')))


class PairTests(unittest.TestCase):
    def test_manual_path_is_read_only(self):
        workflow = pair.HERE.parents[1] / '.github/workflows/native-pair.yml'
        text = workflow.read_text(encoding='utf-8')
        self.assertEqual(text.split('\non:\n')[1].split('\njobs:')[0].strip(),
                         'workflow_dispatch:\n\npermissions:\n  contents: read\n  actions: read')
        self.assertIn("github.ref == 'refs/heads/main'", text)
        self.assertIn("github.repository == '" + pair.gui.REPO + "'", text)
        self.assertIn("persist-credentials: false", text)
        self.assertEqual(text.count('GH_TOKEN:'), 1)
        self.assertLess(text.index('GH_TOKEN:'), text.index('pair.py fetch'))
        self.assertIn('if: always()', text)
        self.assertNotIn('zip', text.split('path: |')[1].lower())
        self.assertNotIn('continue-on-error', text)
        self.assertEqual(text.count('- {runner:'), 3)
        for key, pin in pair.PINS.items():
            self.assertIn('runner: ' + pin['runner'] + ', key: ' + key + ',', text)

    def test_approved_source_and_job_only(self):
        pin = pair.PINS['win64']
        run = dict(repository={'full_name': pair.gui.REPO}, id=pair.RUN,
                   run_number=pair.BUILD['run_number'], run_attempt=1,
                   workflow_id=389383519, path='.github/workflows/native-prerelease.yml',
                   event='workflow_dispatch', head_branch='main', head_sha=pair.SHA,
                   status='completed', conclusion=pair.BUILD['conclusion'])
        owner = dict(id=pair.RUN, head_sha=pair.SHA, head_branch='main',
                     repository_id=1329555580, head_repository_id=1329555580)
        upload = dict(name='native-package-win64', id=pin['artifact_id'], digest=pin['digest'],
                      size_in_bytes=pin['size'], expired=False, workflow_run=owner)
        jobs = [dict(name=name, id=i, run_id=pair.RUN, run_attempt=1, head_sha=pair.SHA,
                     status='completed', conclusion='success')
                for i, name in enumerate(('plan', 'regression', '3.56.0 / win64'), 1)]
        jobs[-1].update(id=pin['job'], labels=['windows-2022'], conclusion=pin['prior'], steps=[
            dict(name=pair.BUILD['steps']['package'], conclusion='success'),
            dict(name=pair.BUILD['steps']['review'], conclusion=pin['prior']),
            dict(name=pair.BUILD['steps']['evidence'], conclusion='success')])
        self.assertEqual(pair.origin('win64', run, jobs, [upload]), upload)
        for change in [dict(expired=True), dict(id=1), dict(digest='sha256:' + '0'*64),
                       dict(workflow_run=dict(owner, id=50823971176))]:
            with self.assertRaises(ValueError):
                pair.origin('win64', run, jobs, [dict(upload, **change)])
        steps = jobs[-1]['steps']
        for bad in (steps[1:], [dict(steps[0], conclusion='failure'), *steps[1:]]):
            with self.assertRaisesRegex(ValueError, 'original'):
                pair.origin('win64', run, [*jobs[:-1], dict(jobs[-1], steps=bad)], [upload])
        jobs[-1]['conclusion'] = 'skipped'
        with self.assertRaises(ValueError):
            pair.origin('win64', run, jobs, [upload])

    def test_no_optimistic_completion(self):
        with TemporaryDirectory() as tmp:
            saved = Path(tmp) / 'copy.vsp3'
            raw = raw_markers()
            with self.assertRaises(ValueError):
                pair.wing_markers(raw, saved)
            saved.write_bytes(b'fixture')
            pair.wing_markers(raw, saved)
            for bad in [raw.replace(b'3.56.0', b'3.57.0'), raw.replace(b'|1', b'|0'),
                        raw.replace(b'WingGeom', b'other'), raw + raw, raw.replace(b'@@DONE', b''),
                        raw.replace(b'special', b'open')]:
                with self.assertRaises(ValueError):
                    pair.wing_markers(bad, saved)

    def test_partial_output_timeout_and_nonzero_retained(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for i, code in enumerate([2, 3221226525, None]):
                def fake(*a, **kw):
                    kw['stdout'].write(b'partial')
                    kw['stderr'].write(b'message')
                    if code is None:
                        raise subprocess.TimeoutExpired('fixture', 120)
                    return subprocess.CompletedProcess([], code)
                out = root / str(i)
                with patch('subprocess.run', side_effect=fake) as func:
                    try:
                        pair.case(Path('fixture'), [], root, out, {}, lambda:self.fail('unexpected validation'))
                    except subprocess.TimeoutExpired:
                        self.assertIsNone(code)
                    self.assertEqual(func.call_count, 1)
                result = json.loads((out / 'record.json').read_bytes())
                self.assertEqual(result['exit_code'], code)
                self.assertNotEqual(result['state'], 'observed')
                self.assertEqual((out / 'stdout.txt').read_bytes(), b'partial')
                self.assertEqual((out / 'stderr.txt').read_bytes(), b'message')

    def test_mac_zero_without_images_cannot_pass(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            evidence = root / 'observations'
            evidence.mkdir()
            with patch('subprocess.run', return_value=subprocess.CompletedProcess([], 0)) as cmd:
                with self.assertRaisesRegex(ValueError, 'incomplete'):
                    pair.collect('macOS-15-arm64-Python3.11', {'official':root / 'en', pair.LOCALIZED: root / 'zh'},
                                 {pair.MODEL:b'wing', pair.FOIL:b'af'}, root, evidence)
                self.assertEqual([c.args[0][2:4] for c in cmd.call_args_list], [['-snap', '67'], ['-snapgeom', '2']]*2)
                for side in pair.SIDES:
                    seen = json.loads((evidence / side / 'observations.json').read_bytes())
                    self.assertTrue(all(x['state'] == 'incomplete' and x['exit_code'] == 0 for x in seen.values()))

    def test_mismatched_package_rejected_before_extract(self):
        with TemporaryDirectory() as tmp:
            work = Path(tmp)
            wrong = work / 'bad.zip'
            wrong.write_bytes(b'wrong')
            with self.assertRaisesRegex(ValueError, 'transport'), patch.object(pair, 'extract_artifact') as extract:
                pair.prepare('win64', wrong, wrong, work / 'new')
            extract.assert_not_called()
            # 下载后只在解压前核一次，等长但摘要不符的官网件仍须拦下。
            op = dict(pair.PINS['win64']['official'], size=wrong.stat().st_size)
            pin = dict(pair.PINS['win64'], official=op, size=wrong.stat().st_size,
                       digest='sha256:' + pair.gui.digest(wrong))
            with patch.dict(pair.PINS, win64=pin), patch.object(pair, 'extract_artifact') as extract:
                with self.assertRaisesRegex(ValueError, 'official ZIP mismatch'):
                    pair.prepare('win64', wrong, wrong, work / 'new')
                extract.assert_not_called()

    def test_no_unfinished_origin_or_replacement_run(self):
        for change in [dict(status='in_progress'), dict(run_number=pair.BUILD['run_number'] + 1),
                       dict(id=50823971176), dict(run_attempt=2),
                       dict(conclusion='success' if pair.BUILD['conclusion'] == 'failure' else 'failure'),
                       dict(head_sha='0'*40)]:
            run = dict(repository={'full_name':pair.gui.REPO}, id=pair.RUN,
                     run_number=pair.BUILD['run_number'], run_attempt=1,
                     workflow_id=389383519, path='.github/workflows/native-prerelease.yml',
                     event='workflow_dispatch', head_branch='main', head_sha=pair.SHA, status='completed', conclusion=pair.BUILD['conclusion'])
            with self.assertRaisesRegex(ValueError, 'original run'):
                pair.origin('win64', dict(run, **change), [], [])



    def test_case_environment(self):
        with TemporaryDirectory() as tmp, patch.dict('os.environ', {'LANG':'en_US.UTF-8', 'CI_EXAMPLE':'ignored'}, clear=True):
            env = pair.application_env(Path(tmp))
            self.assertNotIn('CI_EXAMPLE', env)
            self.assertEqual(env['LANG'], 'en_US.UTF-8')
            self.assertEqual(Path(env['HOME']), Path(tmp) / 'home')
            self.assertEqual((pair.HERE / '.gitattributes').read_text().splitlines()[-1], 'wing.as text eol=lf')
            self.assertEqual(pair.gui.digest(pair.HERE / 'wing.as'), pair.SCRIPT)

    def test_windows_exports_have_matched_commands_and_retain_nonzero_outputs(self):
        with TemporaryDirectory() as tmp:
            work = Path(tmp)
            evidence = work / 'observations'
            evidence.mkdir()
            order = []
            def fake(cmd, **kw):
                cwd = kw['cwd']
                order.append((cmd[0].name, *cmd[1:]))
                if cmd[0].name == 'vspscript.exe':
                    (cwd / 'copy.vsp3').write_bytes(b'example')
                    kw['stdout'].write(raw_markers())
                    return subprocess.CompletedProcess([], 0)
                model = cwd / cmd[1]
                if cmd[-1] == 'tree-names':
                    self.assertEqual(model.read_bytes(), b'shared names')
                    return subprocess.CompletedProcess([], 2)
                self.assertEqual(model.read_bytes(), b'wing')
                self.assertEqual((model.parent / pair.FOIL).read_bytes(), b'profile')
                kw['stdout'].write(b'sample output\r\n')
                kw['stderr'].write(b'sample error\r\n')
                (cwd / cmd[-1] / 'partial.png').write_bytes(b'incomplete')
                return subprocess.CompletedProcess([], 2 if cmd[-1] == 'tree-special' else 3221226525)
            status = {}
            with patch.object(pair, 'make_names', return_value=b'shared names') as seed, patch('subprocess.run', side_effect=fake), self.assertRaisesRegex(ValueError, ','.join(pair.SIDES)):
                pair.collect('win64', {'official':work / 'en', pair.LOCALIZED: work / 'zh'},
                             {pair.MODEL:b'wing', pair.FOIL:b'profile'}, work, evidence, status)
            self.assertEqual(seed.call_count, 1)
            self.assertEqual(status['sides']['official']['tree-names']['model_sha256'], status['sides'][pair.LOCALIZED]['tree-names']['model_sha256'])
            self.assertEqual(order, [
                ('vspscript.exe', '-script', 'wing.as'),
                ('vsp.exe', pair.MODEL, '-snap', '67', '-snapdir', 'main'),
                ('vsp.exe', pair.MODEL, '-snapgeom', '2', '-snapdir', 'wing'),
                ('vsp.exe', pair.MODEL, '-snap', '29', '-snapdir', 'tree'),
                ('vsp.exe', str(pair.SPECIAL), '-snap', '29', '-snapdir', 'tree-special'),
                ('vsp.exe', str(pair.NAMES), '-snap', '29', '-snapdir', 'tree-names')]*2)
            for side in pair.SIDES:
                obs = evidence / side
                for screen in ('main', 'wing', 'tree', 'tree-special'):
                    rec = json.loads((obs / screen / 'record.json').read_bytes())
                    self.assertEqual(rec['exit_code'], 2 if screen == 'tree-special' else 3221226525)
                    self.assertNotEqual(rec['state'], 'observed')
                    self.assertEqual((obs / screen / 'stdout.txt').read_bytes(), b'sample output\r\n')
                    self.assertEqual((obs / screen / 'stderr.txt').read_bytes(), b'sample error\r\n')
                    self.assertEqual((obs / (screen + '-images') / 'partial.png').read_bytes(), b'incomplete')

    def test_changed_sidecar_stops_before_screens(self):
        with TemporaryDirectory() as tmp:
            work = Path(tmp)
            evidence = work / 'observations'
            evidence.mkdir()
            def changed(cmd, **kw):
                (kw['cwd'] / pair.FOIL).write_bytes(b'other')
                return subprocess.CompletedProcess([], 2)
            with patch.object(pair, 'make_names', return_value=None), patch('subprocess.run', side_effect=changed) as proc, self.assertRaisesRegex(ValueError, 'changed paired input'):
                pair.collect('win64', {'official':work / 'en', pair.LOCALIZED: work / 'zh'},
                             {pair.MODEL:b'wing', pair.FOIL:b'profile'}, work, evidence)
            self.assertEqual(proc.call_count, 1)


    def test_tree_width_separate_from_archive(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            write_snapshot(folder, 'Geom_Browser', 275, 671)
            official, zh = {}, {}
            pair.check_images(folder, {'Geom_Browser'}, official, False)
            self.assertEqual(official['export_sizes']['Geom_Browser.png'], [275, 671])
            self.assertNotIn('localized_min_width', official)
            with self.assertRaises(ValueError):
                pair.check_images(folder, {'Geom_Browser'}, zh, True)
            self.assertEqual(zh['image_inventory'], 'complete')
            self.assertEqual(zh['localized_min_width'], 360)
            (folder / 'Geom_Browser.eps').write_bytes(b'invalid EPS header')
            with self.assertRaises(ValueError):
                pair.check_images(folder, {'Geom_Browser'}, {}, False)

    def test_unobserved_after_first_or_second_start_error(self):
        for side, exc in [('official', subprocess.TimeoutExpired('fixture', 120)), (pair.LOCALIZED, OSError())]:
            with self.subTest(side=side), TemporaryDirectory() as tmp:
                root = Path(tmp)
                obs = root / 'obs'
                obs.mkdir()
                status = {}
                def fake(cmd, **kw):
                    if cmd[0].parent.name == side:
                        raise exc
                    return subprocess.CompletedProcess([], 2)
                with patch('subprocess.run', side_effect=fake) as process, self.assertRaises(type(exc)):
                    pair.collect('macOS-15-arm64-Python3.11', {'official':root / 'official', pair.LOCALIZED: root / pair.LOCALIZED},
                                 {pair.MODEL:b't', pair.FOIL:b'a'}, root, obs, status)
                self.assertEqual(process.call_count, 1 if side == 'official' else 3)
                self.assertEqual(status['sides'][side]['main']['state'], type(exc).__name__)
                self.assertIsNone(status['sides'][side]['main']['exit_code'])
                self.assertEqual(status['sides'][pair.LOCALIZED]['wing'], {'state':'not_observed', 'exit_code':None})
                if side == 'official':
                    self.assertEqual(status['sides'][pair.LOCALIZED]['main']['state'], 'not_observed')

    def test_names_are_generated_once_with_the_official_program(self):
        for mode in ('complete', 'wrong_order', 'missing_marker', 'nonzero'):
            with self.subTest(mode=mode), TemporaryDirectory() as tmp:
                root = Path(tmp)
                obs = root / 'obs'
                obs.mkdir()
                def fake(cmd, **kw):
                    self.assertEqual(cmd, [root / 'official/vspscript.exe', '-script', pair.BOUNDARY_SCRIPT])
                    xml = pair.ET.Element('Vsp_Geometry')
                    vehicle = pair.ET.SubElement(xml, 'Vehicle')
                    for name in pair.BOUNDARY_MODEL_NAMES[::(-1 if mode == 'wrong_order' else 1)]:
                        geom = pair.ET.SubElement(vehicle, 'Geom')
                        owner = pair.ET.SubElement(geom, 'ParmContainer')
                        pair.ET.SubElement(owner, 'Name').text = name
                    pair.ET.ElementTree(xml).write(kw['cwd'] / pair.gui.BOUNDARY_MODEL_FILENAME, encoding='utf-8')
                    if mode != 'missing_marker':
                        kw['stdout'].write(b'LOCALIZATION_BOUNDARIES_PASS\n')
                    return subprocess.CompletedProcess([], int(mode == 'nonzero'))
                seed = {}
                with patch('subprocess.run', side_effect=fake) as p:
                    raw = pair.make_names(root / 'official/vspscript.exe', root, obs, seed)
                self.assertEqual(p.call_count, 1)
                self.assertEqual(seed['generated_model_sha256'], pair.gui.digest(obs / 'seed/new-names.vsp3'))
                if mode == 'complete':
                    self.assertEqual(raw, (obs / 'seed/new-names.vsp3').read_bytes())
                    self.assertEqual(seed['persisted_names'], 14)
                else:
                    self.assertIsNone(raw)

    def test_no_model_substitution(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            obs = root / 'obs'
            obs.mkdir()
            status = {}
            with patch.object(pair, 'make_names', return_value=None), patch('subprocess.run', return_value=subprocess.CompletedProcess([], 2)) as proc, self.assertRaises(ValueError):
                pair.collect('win64', {'official':root / 'en', pair.LOCALIZED: root / 'zh'},
                             {pair.MODEL:b'wing', pair.FOIL:b'foil'}, root, obs, status)
            self.assertEqual(proc.call_count, 10)
            for side in status['sides'].values():
                self.assertEqual(side['tree-names']['state'], 'not_observed')
                self.assertEqual(side['tree-names']['reason'], 'no_verified_seed')
                self.assertEqual(side['tree-special']['model_sha256'], side['tree']['model_sha256'])

if __name__ == '__main__':
    unittest.main()
