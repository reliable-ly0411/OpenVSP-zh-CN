"""Offline regressions for the manual, read-only original package checks."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import native_gui as gui
import native_review_60 as review

ROOT = Path(__file__).resolve().parents[1]


class OriginalReviewTests(unittest.TestCase):
    def setUp(self):
        platforms = review.platforms_for(review.VERSION)
        self.target = next(p for p in platforms if p['runner'] == 'ubuntu-24.04-arm')
        self.run = dict(id=review.RUN, head_sha=review.SOURCE, run_attempt=1, run_number=60,
                        workflow_id=389383519, path='.github/workflows/native-prerelease.yml',
                        repository={'full_name': review.REPO}, head_branch='main', event='workflow_dispatch',
                        status='completed', conclusion='success')
        self.jobs = [dict(name='3.56.0 / ' + p['platform'], labels=[p['runner']]) for p in platforms]
        self.jobs.extend(dict(name=n) for n in ['plan', 'regression', 'assemble'])
        for i, job in enumerate(self.jobs):
            job.update(id=i + 1, run_id=review.RUN, head_sha=review.SOURCE,
                       run_attempt=1, status='completed', conclusion='success')
        owner = dict(id=review.RUN, head_sha=review.SOURCE, head_branch='main',
                     repository_id=1329555580, head_repository_id=1329555580)
        self.artifacts = [
            dict(id=key, digest='sha256:' + sha, name=name, expired=False, workflow_run=owner)
            for name, (key, sha) in [('native-release-evidence', review.EVIDENCE),
                                     ('native-package-' + self.target['platform'], review.PACKAGES[self.target['runner']])]
        ]

    def test_manual_main_four_hosted_targets_no_release_or_rebuild(self):
        text = (ROOT / '.github/workflows/native-review-60.yml').read_text()
        self.assertIn('\non:\n  workflow_dispatch:\n\npermissions:\n  contents: read\n  actions: read\n\njobs:', text)
        self.assertIn('runner: [' + ', '.join(review.PACKAGES) + ']', text)
        self.assertIn("github.ref == 'refs/heads/main'", text)
        self.assertIn('persist-credentials: false', text)
        self.assertEqual(text.count('GH_TOKEN:'), 1)
        self.assertIn('if: always()', text)
        self.assertIn('fail-fast: false', text)
        for fragment in ('write', 'continue-on-error', 'publish', 'native_build', 'cmake', 'self-hosted'):
            self.assertNotIn(fragment, text)

    def test_matching_architecture_and_hosted_session_required(self):
        env = dict(GITHUB_REPOSITORY=review.REPO, GITHUB_EVENT_NAME='workflow_dispatch',
                   GITHUB_REF='refs/heads/main', RUNNER_ENVIRONMENT='github-hosted', RUNNER_ARCH='ARM64')
        with patch.dict(os.environ, env), patch('platform.system', return_value='Linux'), \
                patch('platform.machine', return_value='aarch64'):
            self.assertEqual(review.host_target('ubuntu-24.04-arm'), self.target)
            for name in ('macos-15', 'ubuntu-24.04'):
                with self.assertRaises(ValueError):
                    review.host_target(name)
            for key in env:
                with patch.dict(os.environ, {key: 'other'}), self.assertRaises(ValueError):
                    review.host_target('ubuntu-24.04-arm')

    def test_only_original_successful_run_and_pinned_artifacts(self):
        verify = review.original_artifacts
        self.assertEqual(verify(self.run, self.jobs, self.artifacts, self.target)[1], self.artifacts)
        for change in (dict(id=50801209884), dict(head_sha='a' * 40), dict(run_attempt=2),
                       dict(repository={'full_name': 'other/repo'}), dict(workflow_id=1)):
            with self.assertRaises(ValueError):
                verify(dict(self.run, **change), self.jobs, self.artifacts, self.target)
        with self.assertRaises(ValueError):
            verify(self.run, self.jobs[:-1], self.artifacts, self.target)
        for change in (dict(id=1), dict(expired=True), dict(digest='sha256:' + '0' * 64),
                       dict(workflow_run=dict(self.artifacts[1]['workflow_run'], head_repository_id=2))):
            with self.assertRaises(ValueError):
                verify(self.run, self.jobs, [self.artifacts[0], dict(self.artifacts[1], **change)], self.target)

    def test_replaced_download_fails_before_extraction(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(review, 'extract_artifact') as extract:
            (Path(tmp) / '17450784901.zip').write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'differs'):
                review.unpack(self.target, Path(tmp), Path(tmp))
            extract.assert_not_called()

    def test_help_requires_both_versions_and_chinese_usage(self):
        text = 'Vehicle Sketch Pad 3.56.0\nOpenVSP 简体中文 3.56.0-zh-CN.rc.44\n用法：vsp [inputfile.vsp3]'
        gui.verify_help(text, review.VERSION, review.TAG)
        for old in ('3.56.0', 'rc.44', '用法'):
            with self.assertRaises(ValueError):
                gui.verify_help(text.replace(old, 'other', 1), review.VERSION, review.TAG)

    def test_incomplete_or_damaged_output_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / 'snap_manifest.txt').write_text('Main.png\t100\t90\n')
            (folder / 'Main.png').write_bytes(b'bad header and damaged output')
            with self.assertRaisesRegex(ValueError, 'PNG'):
                gui.snapshots(folder, {'Main'})
            (folder / 'snap_manifest.txt').write_text('')
            with self.assertRaisesRegex(ValueError, 'Missing'):
                gui.snapshots(folder, gui.WING)

    def test_nonzero_and_timeout_are_retained_without_retry(self):
        status = {}
        with tempfile.TemporaryDirectory() as tmp, patch.object(gui.shutil, 'copyfile'), \
                patch.object(gui, 'digest'), patch.object(gui.subprocess, 'run') as run:
            run.side_effect = [subprocess.TimeoutExpired('vsp', 120)] + [
                subprocess.CompletedProcess([], 9, stdout=b'') for _ in range(4)]
            with self.assertRaisesRegex(RuntimeError, 'Incomplete'):
                gui.exercise(Path(tmp), Path(tmp), Path(tmp), status, review.VERSION, review.TAG)
            self.assertEqual(run.call_count, 5)
        checks = status['checks']
        self.assertEqual(checks['vsp-help']['error'], 'TimeoutExpired')
        self.assertEqual(checks['wing']['exit_code'], 9)
        self.assertEqual(checks['tree']['error'], 'no_verified_input')
        self.assertFalse(any(c['passed'] for c in checks.values()))
