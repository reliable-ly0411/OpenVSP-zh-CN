"""Offline ZIP checks with inert fixtures. No real program or upload is invoked."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import native_gui as gui
from native_verify import preserve_boundary_model
import test_native_asset_names as assets
import test_native_verify as verify
from check_localization_release import read_version

ROOT = Path(__file__).resolve().parents[1]


class NativeGuiTests(unittest.TestCase):
    def test_same_job_only_and_evidence_outside_assembly(self):
        text = (ROOT / '.github/workflows/native-prerelease.yml').read_text()
        build, assemble = text.split('\n  assemble:\n')
        self.assertIn("permissions:\n  contents: read\n\n", build)
        self.assertIn("fromJSON('" + json.dumps(list(gui.SCREENS), separators=(',', ':')) + "')", build)
        self.assertLess(build.index('id: package'), build.index('id: review'))
        review = build.split('        id: review\n')[1].split('      - name: Upload value-free')[0]
        for part in ("if: env.REVIEW_ZIP == 'true'", 'steps.package.outputs.artifact-id',
                     'steps.package.outputs.artifact-digest', 'python -B tooling/scripts/native_gui.py',
                     "always() &&", "steps.review.outcome == 'failure'", 'name: native-review-',
                     'github.run_id', 'github.run_attempt', 'native-review/status.json',
                     'native-review/*/*.png', 'native-review/*/*.eps',
                     'native-review/*/snap_manifest.txt', 'if-no-files-found: error'):
            self.assertIn(part, review)
        for part in ('continue-on-error', 'token', 'deliverables', 'native-package-', 'native-release-'):
            self.assertNotIn(part, review)
        self.assertIn("if: matrix.runner == 'ubuntu-24.04-arm' && matrix.version == '3.56.0'", build)
        self.assertIn('cmake --build original/build --target vsp --parallel 2', build)
        self.assertIn('WING_REFERENCE_BUILD: ${{ steps.wing_reference.outcome }}', review)
        self.assertIn('pattern: native-package-*', assemble)
        self.assertNotIn('native-review', assemble)

    def test_screen_numbers_match_source(self):
        header = (ROOT / 'src/geom_api/APIDefines.h').read_text(encoding='utf-8')
        gui.check_screens(read_version(), header)
        with self.assertRaises(ValueError):
            gui.check_screens(read_version(), header.replace('VSP_MAIN_SCREEN', 'EXTRA, VSP_MAIN_SCREEN'))

    def test_all_families_reuse_model_and_select_the_right_windows(self):
        for version, main in [('3.56.0', '67'), ('3.57.0', '68'), ('3.57.1', '68')]:
            tag = assets.family_tag(version)
            help_text = f'Vehicle Sketch Pad {version}\nOpenVSP 简体中文 {tag}\n用法：vsp [file]'
            with self.subTest(version=version), tempfile.TemporaryDirectory() as tmp, \
                    patch.object(gui.subprocess, 'run') as run, patch.object(gui, 'snapshots') as snap:
                work = Path(tmp)
                wing = work / 'Official_Examples/vspaero_ex/Swept_Wing_API/TR1208.vsp3'
                wing.parent.mkdir(parents=True)
                wing.write_bytes(b'wing')
                model = verify.FilesystemBoundaryTests().write_model(work)
                run.return_value = subprocess.CompletedProcess([], 0, stdout=help_text.encode())
                status = {}
                gui.exercise(work, work, work, status, version, tag, verified_model=model)
                self.assertEqual(list(status['checks']), ['vspscript-help', 'main', 'wing', 'tree'])
                commands = [c.args[0] for c in run.call_args_list]
                self.assertEqual(len(commands), 4)
                self.assertEqual([c[-4:-2] for c in commands[1:]],
                                 [['-snap', main], ['-snapgeom', '2'], ['-snap', '29']])
                self.assertEqual(commands[3][-5], str(Path('中文 100% & 文件/名称 & Wing 100%.vsp3')))
                self.assertEqual(status['names_input_sha256'], gui.digest(model))
                self.assertEqual(snap.call_args_list[1].args[1:], (gui.WING, 1))
                self.assertEqual(snap.call_args_list[2].args[1:], ({'Geom_Browser'}, 360))

    def test_arm_wing_reference_is_separate_from_zip_checks(self):
        for build, code in [('failure', None), ('success', 0), ('success', 1)]:
            env = dict(WING_REFERENCE_BUILD=build, WING_REFERENCE_SHA='a' * 40)
            with self.subTest(build=build, code=code), tempfile.TemporaryDirectory() as tmp, \
                    patch.dict(os.environ, env), patch.object(gui.subprocess, 'run') as run, \
                    patch.object(gui, 'snapshots'), patch.object(gui, 'verify_help', return_value={}):
                work = Path(tmp)
                case = work / 'Official_Examples/vspaero_ex/Swept_Wing_API'
                case.mkdir(parents=True)
                for name in ('TR1208.vsp3', 'NACA63A012.af'):
                    (case / name).write_bytes(name.encode())
                original_vsp = work.parent / 'original/build/vsp/vsp'
                run.side_effect = lambda cmd, **kw: subprocess.CompletedProcess(
                    cmd, code if original_vsp in cmd else 0, stdout=b'')
                status = {}
                gui.exercise(work, work, work, status, '3.56.0', 'tag', verified_model=case / 'TR1208.vsp3')
                self.assertEqual(status['sidecar_sha256'], gui.digest(work / 'NACA63A012.af'))
                self.assertEqual(list(status['checks']), ['vspscript-help', 'main', 'wing', 'tree'])
                ref = status['upstream']
                self.assertEqual(ref['build'], build)
                if code is None:
                    self.assertNotIn('upstream-wing', ref)
                    self.assertEqual(run.call_count, 4)
                else:
                    local, original = [call.args[0] for call in run.call_args_list[2:4]]
                    self.assertIn(original_vsp, original)
                    self.assertEqual(original[-5:-1], local[-5:-1])
                    self.assertEqual(ref['upstream-wing']['exit_code'], code)
                    self.assertEqual(ref['upstream-wing']['passed'], code == 0)

    def fixture(self, workspace, platform=None):
        version = read_version()
        tag, folders, _, reports = assets.NativeAssetGateTests().fixture(workspace, version)
        targets = assets.targets(version)
        index = 0 if platform is None else next(i for i, t in enumerate(targets) if t['platform'] == platform)
        target = targets[index]
        (folders / target['platform']).rename(workspace / 'deliverables')
        source = workspace / 'source/src/geom_api'
        source.mkdir(parents=True)
        (source / 'APIDefines.h').write_bytes((ROOT / 'src/geom_api/APIDefines.h').read_bytes())
        original = verify.FilesystemBoundaryTests().write_model(workspace)
        boundary = gui.verify_boundary_output(workspace)
        boundary['sha256'] = preserve_boundary_model(workspace, workspace)
        model = workspace / 'gui-input' / original.name
        self.assertEqual(original.read_bytes(), model.read_bytes())
        report = reports[index]
        report.update(workflow_sha=assets.SOURCE, gui_review='pending visual review',
                      filesystem_boundary=boundary)
        path = workspace / 'deliverables/verification.json'
        path.write_text(json.dumps(report))
        env = dict(SOURCE_SHA=assets.SOURCE, NEW_TAG=tag, BACKFILL_TAG=tag, BACKFILL_SHA=assets.SOURCE,
                   GITHUB_SHA=assets.SOURCE, GITHUB_WORKFLOW_SHA=assets.SOURCE, GITHUB_JOB='build',
                   GITHUB_RUN_ID=assets.RUN, GITHUB_RUN_ATTEMPT='1', BACKFILL_VERSION=version,
                   BACKFILL_ARCH=target['arch'], BACKFILL_PYTHON=target['python'],
                   BACKFILL_PLATFORM=target['platform'], REVIEW_RUNNER=target['runner'],
                   PACKAGE_ID='999', PACKAGE_DIGEST='a' * 64, NATIVE_REPORT_SHA256=gui.digest(path))
        return env, target, report, model

    def test_pending_and_unchanged_zip_on_success_and_failure(self):
        for fail in (False, True):
            with self.subTest(fail=fail), tempfile.TemporaryDirectory() as tmp:
                workspace = Path(tmp)
                env, target, report, model = self.fixture(workspace)
                with patch.dict(os.environ, env), patch.object(gui, 'host_target', return_value=target), \
                        patch.object(gui, 'exercise') as capture:
                    if fail:
                        partial = workspace / 'native-review' / 'tree'

                        def incomplete(*args, **kwargs):
                            partial.mkdir()
                            (partial / 'snap_manifest.txt').write_bytes(b'partial')
                            raise RuntimeError('incomplete')

                        capture.side_effect = incomplete
                        with self.assertRaises(RuntimeError):
                            gui.review_job(workspace)
                    else:
                        gui.review_job(workspace)
                    self.assertEqual(capture.call_args.kwargs['verified_model'], model)
                    self.assertTrue((capture.call_args.args[0] / 'fixture.txt').is_file())
                status = json.loads((workspace / 'native-review/status.json').read_bytes())
                self.assertEqual(status['manual_visual_review'], 'pending')
                self.assertEqual(status['phase'], 'exercise' if fail else 'captured')
                if fail:
                    self.assertEqual(status['outputs'], {'tree/snap_manifest.txt': gui.digest(partial / 'snap_manifest.txt')})
                self.assertEqual(status['artifact_id'], '999')
                self.assertEqual(status['sha256'], report['sha256'])
                self.assertTrue(status['zip_unchanged'])
                self.assertEqual(gui.digest(workspace / 'deliverables/verification.json'), env['NATIVE_REPORT_SHA256'])

    def test_reject_mismatch_before_extraction_and_keep_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            env, target, report, model = self.fixture(workspace)
            package = workspace / 'deliverables' / report['archive']
            for key in ('GITHUB_RUN_ID', 'GITHUB_WORKFLOW_SHA', 'BACKFILL_PLATFORM', 'BACKFILL_TAG',
                        'PACKAGE_ID', 'PACKAGE_DIGEST', 'NATIVE_REPORT_SHA256', 'model', 'zip'):
                if key == 'model':
                    model.write_bytes(model.read_bytes() + b'\n')
                if key == 'zip':
                    package.write_bytes(b'changed')
                with self.subTest(key=key), patch.dict(os.environ, {**env, key: 'other'}), \
                        patch.object(gui, 'host_target', return_value=target), \
                        patch.object(gui, 'extract_verified') as extract:
                    reason = {'model': 'input mismatch', 'zip': 'Package bytes'}.get(key, '.')
                    with self.assertRaisesRegex(ValueError, reason):
                        gui.review_job(workspace)
                    extract.assert_not_called()
                    review = workspace / 'native-review'
                    status = json.loads((review / 'status.json').read_bytes())
                    self.assertEqual(status['error'], 'ValueError')
                    self.assertEqual(status['manual_visual_review'], 'pending')
                    review.rename(workspace / key)
