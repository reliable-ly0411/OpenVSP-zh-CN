"""Exact new-rc archive names and unchanged historical naming contracts, offline."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import backfill_plan
import native_plan
import native_promote
import native_release
import native_verify
import release_asset_names
from backfill_verify import digest
from check_localization_release import AIRSHOW_356_MODELS
from test_native_functional import functional_summary
from test_native_release import DELIVERY_BEFORE_356, FakeGitHub


# Independent literal expectations: eight supported families, five targets each.
EXPECTED_NAMES = {
    '3.51.2': (
        'OpenVSP-3.51.2-Ubuntu-24.04_amd64-zh-CN.zip',
        'OpenVSP-3.51.2-Ubuntu-24.04_arm64-Python3.12-zh-CN.zip',
        'OpenVSP-3.51.2-win64-Python3.11-zh-CN.zip',
        'OpenVSP-3.51.2-macos-14-ARM64-Python3.11-zh-CN.zip',
        'OpenVSP-3.51.2-macos-15-intel-X64-Python3.11-zh-CN.zip',
    ),
    '3.51.3': (
        'OpenVSP-3.51.3-Ubuntu-24.04_amd64-zh-CN.zip',
        'OpenVSP-3.51.3-Ubuntu-24.04_arm64-Python3.12-zh-CN.zip',
        'OpenVSP-3.51.3-win64-Python3.11-zh-CN.zip',
        'OpenVSP-3.51.3-macos-14-ARM64-Python3.11-zh-CN.zip',
        'OpenVSP-3.51.3-macos-15-intel-X64-Python3.11-zh-CN.zip',
    ),
    '3.53.0': (
        'OpenVSP-3.53.0-Ubuntu-24.04_amd64-zh-CN.zip',
        'OpenVSP-3.53.0-Ubuntu-24.04_arm64-Python3.12-zh-CN.zip',
        'OpenVSP-3.53.0-win64-Python3.11-zh-CN.zip',
        'OpenVSP-3.53.0-macos-14-ARM64-Python3.11-zh-CN.zip',
        'OpenVSP-3.53.0-macos-15-intel-X64-Python3.11-zh-CN.zip',
    ),
    '3.54.0': (
        'OpenVSP-3.54.0-Ubuntu-24.04_amd64-zh-CN.zip',
        'OpenVSP-3.54.0-Ubuntu-24.04_arm64-Python3.12-zh-CN.zip',
        'OpenVSP-3.54.0-win64-Python3.11-zh-CN.zip',
        'OpenVSP-3.54.0-macos-14-ARM64-Python3.11-zh-CN.zip',
        'OpenVSP-3.54.0-macos-15-intel-X64-Python3.11-zh-CN.zip',
    ),
    '3.55.0': (
        'OpenVSP-3.55.0-Ubuntu-24.04_amd64-zh-CN.zip',
        'OpenVSP-3.55.0-Ubuntu-24.04_arm64-Python3.12-zh-CN.zip',
        'OpenVSP-3.55.0-win64-Python3.11-zh-CN.zip',
        'OpenVSP-3.55.0-macos-14-ARM64-Python3.11-zh-CN.zip',
        'OpenVSP-3.55.0-macos-15-intel-X64-Python3.11-zh-CN.zip',
    ),
    '3.56.0': (
        'OpenVSP-3.56.0-Ubuntu-24.04_amd64-zh-CN.zip',
        'OpenVSP-3.56.0-Ubuntu-24.04_arm64-Python3.12-zh-CN.zip',
        'OpenVSP-3.56.0-win64-Python3.11-zh-CN.zip',
        'OpenVSP-3.56.0-macos-15-ARM64-Python3.11-zh-CN.zip',
        'OpenVSP-3.56.0-macos-15-intel-X64-Python3.11-zh-CN.zip',
    ),
    '3.57.0': (
        'OpenVSP-3.57.0-Ubuntu-24.04_amd64-zh-CN.zip',
        'OpenVSP-3.57.0-Ubuntu-24.04_arm64-Python3.12-zh-CN.zip',
        'OpenVSP-3.57.0-win64-Python3.11-zh-CN.zip',
        'OpenVSP-3.57.0-macos-15-ARM64-Python3.11-zh-CN.zip',
        'OpenVSP-3.57.0-macos-15-intel-X64-Python3.11-zh-CN.zip',
    ),
    '3.57.1': (
        'OpenVSP-3.57.1-Ubuntu-24.04_amd64-zh-CN.zip',
        'OpenVSP-3.57.1-Ubuntu-24.04_arm64-Python3.12-zh-CN.zip',
        'OpenVSP-3.57.1-win64-Python3.11-zh-CN.zip',
        'OpenVSP-3.57.1-macos-15-ARM64-Python3.11-zh-CN.zip',
        'OpenVSP-3.57.1-macos-15-intel-X64-Python3.11-zh-CN.zip',
    ),
}
TARGETS = (
    dict(platform='Ubuntu-24.04_amd64', runner='ubuntu-24.04', arch='x86_64', python='3.12', llvm=''),
    dict(platform='Ubuntu-24.04_arm64-Python3.12', runner='ubuntu-24.04-arm', arch='aarch64', python='3.12', llvm=''),
    dict(platform='win64', runner='windows-2022', arch='x86_64', python='3.11', llvm=''),
    dict(platform='macOS-14-arm64-Python3.11', runner='macos-14', arch='arm64', python='3.11', llvm='16'),
    dict(platform='macOS-15-x86_64-Python3.11', runner='macos-15-intel', arch='x86_64', python='3.11', llvm='16'),
)
SOURCE, WORKFLOW, RUN = 'a' * 40, 'b' * 40, '123'


def targets(version):
    if version not in ('3.56.0', '3.57.0', '3.57.1'):
        return TARGETS
    arm = dict(platform='macOS-15-arm64-Python3.11', runner='macos-15', arch='arm64', python='3.11', llvm='16')
    return (*TARGETS[:3], arm, TARGETS[4])


def family_tag(version):
    return native_plan.next_public_tag(version) or f'{version}-zh-CN.rc.1'


class NativeAssetNameTests(unittest.TestCase):
    def test_356_unpublished_tags_do_not_select_the_revision(self):
        tag = family_tag('3.56.0')
        pinned = '50a86dac0ce9985038f6c8c0da4a7166113ff51e'
        # 只模拟 Git 返回值，不创建标签或切换工作树。
        replies = {
            ('rev-parse', 'HEAD'): SOURCE,
            ('rev-parse', '--is-shallow-repository'): 'false',
            ('rev-parse', 'refs/tags/3.56.0-zh-CN.rc.44^{commit}'): pinned,
            ('tag', '--list'): '3.56.0-zh-CN.rc.46',
            ('tag', '--list', tag): '',
            ('status', '--porcelain', '--untracked-files=no'): '',
        }
        root = Path('source')
        cmake = 'SET(VSPVER_MAJOR 3)\nSET(VSPVER_MINOR 56)\nSET(VSPVER_PATCH 0)\n'
        notes = native_plan.upstream_release_notes('3.56.0')
        with patch.object(native_plan, 'check_mainline') as lineage, \
             patch.object(native_plan, 'upstream_release_notes', return_value=notes), \
             patch.object(Path, 'read_text', return_value=cmake), \
             patch.object(native_plan.subprocess, 'check_output',
                          side_effect=lambda args, **kw: replies[tuple(args[3:])]), \
             patch.object(native_plan.subprocess, 'run') as ancestor:
            self.assertEqual(native_plan.validate_source(root, SOURCE, tag), '3.56.0')
            ancestor.assert_any_call(
                ['git', '-C', str(root), 'merge-base', '--is-ancestor', pinned, SOURCE], check=True)
            official = 'ca4958f2cf98d5e787a2a3fa37efb497e4903902'
            ancestor.assert_any_call(
                ['git', '-C', str(root), 'merge-base', '--is-ancestor', official, SOURCE], check=True)
            lineage.assert_called_once_with(unittest.mock.ANY, '3.56.0', SOURCE, pinned, official)
            replies['tag', '--list', tag] = tag
            replies['rev-parse', f'refs/tags/{tag}^{{commit}}'] = 'c' * 40
            with self.assertRaisesRegex(ValueError, 'exact source'):
                native_plan.validate_source(root, SOURCE, tag)

    def test_all_family_names_match_literal_expectations(self):
        self.assertEqual(set(EXPECTED_NAMES), {v for v, _, _ in native_plan.RELEASES})
        self.assertNotIn('3.56.0', {v for v, _, _ in backfill_plan.RELEASES})
        for version, names in EXPECTED_NAMES.items():
            with self.subTest(version=version):
                self.assertEqual(tuple(native_plan.asset_name(version, p['platform']) for p in targets(version)), names)

    def test_mapping_covers_only_native_ids_and_all_names_are_unique(self):
        self.assertEqual(set(native_plan.ARCHIVE_PLATFORMS), {p['platform'] for v in EXPECTED_NAMES for p in targets(v)})
        names = [native_plan.asset_name(v, p['platform']) for v in EXPECTED_NAMES for p in targets(v)]
        self.assertEqual(len(names), 40)
        self.assertEqual(len(set(names)), 40)
        for name in names:
            self.assertEqual(Path(name).name, name)
            self.assertTrue(name.endswith('-zh-CN.zip'))

    def test_build_ids_runners_architectures_abis_and_llvm_do_not_change(self):
        self.assertEqual(native_plan.PLATFORMS, TARGETS)
        for version in EXPECTED_NAMES:
            tag = family_tag(version)
            self.assertEqual(native_plan.matrix(SOURCE, tag)['include'],
                             [dict(version=version, tag=tag, sha=SOURCE, **p) for p in targets(version)])
            jobs = ['plan', 'regression', 'assemble'] + [version + ' / ' + p['platform'] for p in targets(version)]
            native_promote.validate_jobs([dict(name=name, status='completed', conclusion='success') for name in jobs], version)

    def test_windows_name_always_records_the_actual_python_abi(self):
        target = next(p for p in native_plan.PLATFORMS if p['platform'] == 'win64')
        for version in EXPECTED_NAMES:
            name = native_plan.asset_name(version, 'win64')
            self.assertEqual(name, EXPECTED_NAMES[version][2])
            self.assertIn('-Python' + target['python'], name)

    def test_unknown_versions_platforms_and_public_spelling_aliases_are_rejected(self):
        for platform in ('win64-Python3.11', 'macos-14-ARM64-Python3.11',
                         'macos-15-intel-X64-Python3.11', '../win64', 'Windows-x64', None):
            with self.subTest(platform=platform), self.assertRaises(ValueError):
                native_plan.asset_name('3.55.0', platform)
        for version in ('3.56.1', '3.55.0-zh-CN.rc.1', '../3.55.0', None):
            with self.subTest(version=version), self.assertRaises(ValueError):
                native_plan.asset_name(version, 'win64')

    def test_packager_release_and_promotion_share_the_only_naming_function(self):
        for module in (native_verify, native_release, native_promote):
            self.assertIs(module.asset_name, native_plan.asset_name)

    def test_historical_dual_platform_names_and_candidates_are_unchanged(self):
        for version, tag, _ in backfill_plan.RELEASES:
            for platform, suffix in (('Ubuntu-24.04-x86_64', 'Ubuntu-24.04_amd64'),
                                     ('Windows-x64', 'win64')):
                with self.subTest(tag=tag, platform=platform):
                    name = f'OpenVSP-{version}-{suffix}-zh-CN.zip'
                    self.assertEqual(release_asset_names.asset_name(tag, platform), name)
                    self.assertEqual(release_asset_names.asset_candidates(tag, platform),
                                     (name, f'OpenVSP-{tag}-{platform}.zip'))

    def test_historical_backfill_platforms_and_archive_expression_are_unchanged(self):
        self.assertEqual(tuple(p['platform'] for p in backfill_plan.PLATFORMS), (
            'macOS-14-arm64-Python3.11', 'macOS-15-x86_64-Python3.11', 'Ubuntu-24.04_arm64-Python3.12'))
        script = Path(__file__).with_name('backfill_verify.py').read_text(encoding='utf-8')
        # Backfill deliberately keeps its historical formatter, independent of native_plan.
        self.assertIn('name = f"OpenVSP-{os.environ[\'BACKFILL_VERSION\']}-{os.environ[\'BACKFILL_PLATFORM\']}-zh-CN.zip"', script)
        self.assertNotIn('from native_plan import', script)
        self.assertEqual(len(backfill_plan.matrix('all')['include']), 15)


class NativeAssetGateTests(unittest.TestCase):
    def test_356_cpack_directory_is_normalized_only_after_matching_the_tag(self):
        tag = family_tag('3.56.0')
        for target, name in zip(targets('3.56.0'), EXPECTED_NAMES['3.56.0']):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as temp:
                stage = Path(temp)
                root = stage / 'OpenVSP-3.56.0-zh-CN.rc.46-Linux-x86_64'
                root.mkdir()
                with self.assertRaisesRegex(ValueError, 'requested tag'):
                    native_verify.staged_root(stage, '3.56.0', tag, target['platform'])
                root.rename(stage / f'OpenVSP-{tag}-platform')
                final = native_verify.staged_root(stage, '3.56.0', tag, target['platform'])
                self.assertEqual(final.name, Path(name).stem)
                self.assertTrue(final.is_dir())

    def fixture(self, root, version, readme=None):
        tag = family_tag(version)
        artifacts, output = root / 'artifacts', root / 'public'
        reports = []
        for target, name in zip(targets(version), EXPECTED_NAMES[version]):
            folder = artifacts / target['platform']; folder.mkdir(parents=True)
            package = folder / name
            prefix = package.stem if version in ('3.56.0', '3.57.0', '3.57.1') else 'OpenVSP'
            with zipfile.ZipFile(package, 'w') as z:
                z.writestr(prefix + '/fixture.txt', 'Inert fixture for ' + target['platform'])
                if readme is not None and target['platform'] == 'Ubuntu-24.04_amd64':
                    z.writestr(prefix + '/README_zh-CN.md', readme)
                if version in ('3.56.0', '3.57.0', '3.57.1'):
                    for filename in ('requirements.txt', 'requirements-dev.txt'):
                        z.writestr(prefix + '/python/' + filename, 'numpy==1.26.4\n')
                    for model in AIRSHOW_356_MODELS:
                        path = Path(__file__).resolve().parents[1] / 'examples/Complete_Aircraft' / model
                        z.write(path, prefix + '/Official_Examples/Complete_Aircraft/' + path.name, zipfile.ZIP_DEFLATED)
            report = dict(schema=2, tag=tag, source_sha=SOURCE, version=version,
                          platform=target['platform'], architecture=target['arch'], python=target['python'],
                          workflow_sha=WORKFLOW, run_id=RUN, archive=name, bytes=package.stat().st_size,
                          sha256=digest(package), source_tracked_files_clean=True,
                          checks=sorted(native_plan.REQUIRED_CHECKS), requirements_install={'numpy': '1.26.4'},
                          functional_smoke=functional_summary())
            if version in ('3.56.0', '3.57.0', '3.57.1'):
                report.update(build_numpy='1.26.4', source_worktree_clean=True)
            reports.append(report)
            (folder / 'verification.json').write_text(json.dumps(report), encoding='utf-8')
        return tag, artifacts, output, reports

    def test_all_families_assemble_extract_validate_reports_manifest_and_gui_hash(self):
        for version, names in EXPECTED_NAMES.items():
            with self.subTest(version=version), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                tag, artifacts, output, reports = self.fixture(root, version)
                native_release.prepare_assets(artifacts, output, SOURCE, tag, RUN, WORKFLOW)
                expected = set(names) | {'SHA256SUMS.txt'}
                self.assertEqual({p.name for p in output.iterdir()}, expected)
                self.assertEqual(set(native_release.verify_manifest(output, version)), set(names))
                evidence = dict(schema=1, source_sha=SOURCE, tag=tag, run_id=RUN, workflow_sha=WORKFLOW,
                                manifest_sha256=digest(output / 'SHA256SUMS.txt'), reports=reports)
                archive, extracted = root / 'artifact.zip', root / 'extracted'
                with zipfile.ZipFile(archive, 'w') as z:
                    for path in output.iterdir():
                        z.write(path, path.name)
                native_promote.extract_artifact(archive, extracted, expected)
                native_promote.validate_evidence(evidence, extracted, SOURCE, tag, RUN, WORKFLOW)
                review = dict(manifest_sha256=evidence['manifest_sha256'],
                              linux_gui_sha256=digest(extracted / names[0]), validation_note='Inert test fixture')
                native_release.validate_gui_review(extracted, version, review)
                with self.assertRaises(ValueError):
                    native_release.validate_gui_review(extracted, version, dict(review, linux_gui_sha256=digest(extracted / names[2])))

    def test_new_reports_need_independent_build_runtime_and_worktree_evidence(self):
        with tempfile.TemporaryDirectory() as temp:
            tag, artifacts, output, reports = self.fixture(Path(temp), '3.57.0')
            native_release.prepare_assets(artifacts, output, SOURCE, tag, RUN, WORKFLOW)
            evidence = dict(schema=1, source_sha=SOURCE, tag=tag, run_id=RUN, workflow_sha=WORKFLOW,
                            manifest_sha256=digest(output / 'SHA256SUMS.txt'), reports=reports)
            original = reports[0]
            path = artifacts / original['platform'] / 'verification.json'
            for key, value, error in (
                ('build_numpy', None, 'build NumPy'), ('build_numpy', '1.26.5', 'build NumPy'),
                ('requirements_install', {'numpy': '2.0.0'}, 'runtime NumPy'),
                ('source_tracked_files_clean', 1, 'tracked source'),
                ('source_worktree_clean', None, 'worktree'), ('source_worktree_clean', False, 'worktree'),
                ('source_worktree_clean', 1, 'worktree'),
            ):
                with self.subTest(key=key, value=value):
                    reports[0] = dict(original, **{key: value})
                    if value is None:
                        del reports[0][key]
                    path.write_text(json.dumps(reports[0]), encoding='utf-8')
                    with self.assertRaisesRegex(ValueError, error):
                        native_release.prepare_assets(artifacts, Path(temp) / 'rejected', SOURCE, tag, RUN, WORKFLOW)
                    with self.assertRaisesRegex(ValueError, error):
                        native_promote.validate_evidence(evidence, output, SOURCE, tag, RUN, WORKFLOW)

    def test_package_pins_are_rechecked_even_with_matching_zip_hash(self):
        with tempfile.TemporaryDirectory() as temp:
            tag, artifacts, _, reports = self.fixture(Path(temp), '3.57.1')
            report = reports[0]
            package = artifacts / report['platform'] / report['archive']
            with zipfile.ZipFile(package) as archive:
                files = {name: archive.read(name) for name in archive.namelist()}
            for name, bad in (('requirements.txt', b'# numpy==1.26.4\n'),
                              ('requirements-dev.txt', b'numpy==2.0.0\n'),
                              ('requirements-dev.txt', None)):
                with self.subTest(name=name, bad=bad):
                    member = f'{package.stem}/python/{name}'
                    with zipfile.ZipFile(package, 'w') as archive:
                        for path, data in files.items():
                            if path != member:
                                archive.writestr(path, data)
                        if bad is not None:
                            archive.writestr(member, bad)
                    report.update(bytes=package.stat().st_size, sha256=digest(package))
                    with self.assertRaisesRegex(ValueError, name):
                        native_release.validate_report(report, package, SOURCE, tag, RUN, WORKFLOW)

    def test_356_bad_models_block_assembly_even_with_matching_report_hash(self):
        with tempfile.TemporaryDirectory() as temp:
            tag, artifacts, output, reports = self.fixture(Path(temp), '3.56.0')
            report = reports[0]
            package = artifacts / report['platform'] / report['archive']
            with zipfile.ZipFile(package, 'a') as z:
                z.writestr(package.stem + '/Official_Examples/Complete_Aircraft/extra.vsp3', b'unexpected')
            report.update(bytes=package.stat().st_size, sha256=digest(package))
            (package.parent / 'verification.json').write_text(json.dumps(report))
            with self.assertRaisesRegex(ValueError, 'Airshow'):
                native_release.prepare_assets(artifacts, output, SOURCE, tag, RUN, WORKFLOW)
            self.assertFalse(output.exists())

    def test_356_wrong_root_rejected_even_with_matching_hash(self):
        with tempfile.TemporaryDirectory() as temp:
            tag, artifacts, output, reports = self.fixture(Path(temp), '3.56.0')
            report = reports[0]
            package = artifacts / report['platform'] / report['archive']
            with zipfile.ZipFile(package, 'a') as z:
                z.writestr(package.stem.replace('3.56.0', '3.57.0') + '/other.txt', b'wrong revision')
            report.update(bytes=package.stat().st_size, sha256=digest(package))
            with self.assertRaisesRegex(ValueError, 'extracted root'):
                native_release.validate_report(report, package, SOURCE, tag, RUN, WORKFLOW)

    @patch.object(native_plan, 'LAST_DELIVERY', DELIVERY_BEFORE_356)
    def test_356_passed_fixture_and_gui_hash_cannot_clear_linux_blocker(self):
        with tempfile.TemporaryDirectory() as temp:
            tag, artifacts, output, _ = self.fixture(Path(temp), '3.56.0')
            native_release.prepare_assets(artifacts, output, SOURCE, tag, RUN, WORKFLOW)
            review = dict(manifest_sha256=digest(output / 'SHA256SUMS.txt'),
                          linux_gui_sha256=digest(output / EXPECTED_NAMES['3.56.0'][0]),
                          validation_note='Inert fixture')
            client = FakeGitHub()
            with self.assertRaisesRegex(ValueError, '3.56.0 暂停晋级'):
                native_release.publish(client, output, SOURCE, tag, review)
            self.assertEqual(client.writes, [])

    def test_packaged_changes_reject_missing_empty_or_ambiguous_notes(self):
        tag = family_tag('3.57.1')
        heading = f'## {tag}\n'
        notes = '**本地变化**\n- 本版变化。\n'
        with tempfile.TemporaryDirectory() as temp:
            package = Path(temp) / EXPECTED_NAMES['3.57.1'][0]
            for text in (f'## {tag}0\n' + notes, heading + '**本地变化**\n', heading + notes * 2,
                         (heading + notes) * 2, heading + notes + '非列表审阅记录'):
                with zipfile.ZipFile(package, 'w') as archive:
                    archive.writestr(f'{package.stem}/README_zh-CN.md', text)
                with self.subTest(text=text), self.assertRaises(ValueError):
                    native_release.packaged_changes(package, tag)

    def test_3571_fake_release_title_body_and_assets_share_one_tag(self):
        # 正文只取当批原包中的本地变化，续发编号按真实交付记录推算。
        with tempfile.TemporaryDirectory() as temp, patch.object(native_release, 'REVIEW_DIR', Path(temp)):
            changes = '- 本次冻结的显示修正。\n  保留原有显示精度。\n- 保留用户名称。'
            readme = (f'## {family_tag("3.57.1")}\n\n**本地变化**\n\n{changes}\n\n'
                      '**验证范围**\n\n- 冻结时未验。\n\n## 3.57.1-zh-CN.rc.3\n\n**本地变化**\n\n- 旧版变化。\n')
            tag, artifacts, output, _ = self.fixture(Path(temp), '3.57.1', readme)
            native_release.prepare_assets(artifacts, output, SOURCE, tag, RUN, WORKFLOW)
            review = dict(manifest_sha256=digest(output / 'SHA256SUMS.txt'),
                          linux_gui_sha256=digest(output / EXPECTED_NAMES['3.57.1'][0]),
                          validation_note='Inert fixture')
            client = FakeGitHub()
            build = dict(tag=tag, source_sha=SOURCE, run_attempt=1, build_run_id=RUN,
                         evidence_sha256='c' * 64, manifest_sha256=review['manifest_sha256'],
                         linux_gui_sha256=review['linux_gui_sha256'])
            review.update(build)
            summary = '离线样本仅核对摘要传递，屏幕未观察。'
            path = Path(temp) / (tag + '.json')
            path.write_text(json.dumps(dict(build=build, summary=summary)))
            for change in (dict(build_run_id='456'), dict(run_attempt=2), dict(evidence_sha256='d' * 64)):
                with self.assertRaisesRegex(ValueError, '原构建'):
                    native_release.publish(client, output, SOURCE, tag, dict(review, **change))
            self.assertEqual(client.writes, [])
            client.fail_upload = 1
            with self.assertRaises(RuntimeError):
                native_release.publish(client, output, SOURCE, tag, review)
            writes = list(client.writes)
            title = client.release['name']
            client.release['name'] = 'Conflicting internal placeholder'
            with self.assertRaisesRegex(ValueError, 'Conflicting draft'):
                native_release.publish(client, output, SOURCE, tag, review)
            self.assertEqual(client.writes, writes)
            client.release['name'] = title
            client.fail_upload = None
            result = native_release.publish(client, output, SOURCE, tag, review)
            self.assertIn(summary, result['body'])
            self.assertNotIn(review['validation_note'], result['body'])
            self.assertIn(f'## 本地变化\n\n{changes}\n\n## 下载与校验', result['body'])
            self.assertEqual(result['name'], f"OpenVSP 3.57.1 简体中文版（RC {tag.rsplit('.', 1)[1]}）")
            self.assertEqual(result['tag_name'], tag)
            for name in EXPECTED_NAMES['3.57.1']:
                self.assertIn(name, result['body'])

    def test_old_windows_and_mac_report_names_are_rejected_without_fallback(self):
        with tempfile.TemporaryDirectory() as temp:
            tag, artifacts, output, reports = self.fixture(Path(temp), '3.55.0')
            native_release.prepare_assets(artifacts, output, SOURCE, tag, RUN, WORKFLOW)
            evidence = dict(schema=1, source_sha=SOURCE, tag=tag, run_id=RUN, workflow_sha=WORKFLOW,
                            manifest_sha256=digest(output / 'SHA256SUMS.txt'), reports=reports)
            for index in (2, 3, 4):
                bad = copy.deepcopy(evidence)
                bad['reports'][index]['archive'] = f'OpenVSP-3.55.0-{TARGETS[index]["platform"]}-zh-CN.zip'
                with self.subTest(platform=TARGETS[index]['platform']), self.assertRaises(ValueError):
                    native_promote.validate_evidence(bad, output, SOURCE, tag, RUN, WORKFLOW)

    def test_old_archive_names_block_assembly_before_staging(self):
        for index in (2, 3, 4):
            with self.subTest(platform=TARGETS[index]['platform']), tempfile.TemporaryDirectory() as temp:
                tag, artifacts, output, reports = self.fixture(Path(temp), '3.55.0')
                folder = artifacts / TARGETS[index]['platform']
                old = f'OpenVSP-3.55.0-{TARGETS[index]["platform"]}-zh-CN.zip'
                (folder / EXPECTED_NAMES['3.55.0'][index]).rename(folder / old)
                reports[index]['archive'] = old
                (folder / 'verification.json').write_text(json.dumps(reports[index]), encoding='utf-8')
                with self.assertRaises(ValueError):
                    native_release.prepare_assets(artifacts, output, SOURCE, tag, RUN, WORKFLOW)
                self.assertFalse(output.exists())

    def test_old_archive_names_and_matching_checksums_are_rejected(self):
        for index in (2, 3, 4):
            with self.subTest(platform=TARGETS[index]['platform']), tempfile.TemporaryDirectory() as temp:
                tag, artifacts, output, _ = self.fixture(Path(temp), '3.55.0')
                native_release.prepare_assets(artifacts, output, SOURCE, tag, RUN, WORKFLOW)
                old = f'OpenVSP-3.55.0-{TARGETS[index]["platform"]}-zh-CN.zip'
                new = EXPECTED_NAMES['3.55.0'][index]
                (output / new).rename(output / old)
                manifest = output / 'SHA256SUMS.txt'
                manifest.write_text(manifest.read_text().replace(new, old))
                with self.assertRaises(ValueError):
                    native_release.verify_manifest(output, '3.55.0')
                artifact = Path(temp) / 'old-names.zip'
                with zipfile.ZipFile(artifact, 'w') as z:
                    for path in output.iterdir():
                        z.write(path, path.name)
                with self.assertRaises(ValueError):
                    native_promote.extract_artifact(artifact, Path(temp) / 'extracted',
                                                   set(EXPECTED_NAMES['3.55.0']) | {'SHA256SUMS.txt'})
                self.assertEqual(list((Path(temp) / 'extracted').iterdir()), [])


if __name__ == '__main__':
    unittest.main()
