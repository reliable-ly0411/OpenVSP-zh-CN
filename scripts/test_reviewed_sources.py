"""跨版本资源与汉化版本校验，仅使用本地文件和临时 ZIP。"""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import check_localization_release as guard
from upstream_release_notes import upstream_release_notes
from backfill_package import check_packaged_models, graphics_notices


class ReviewedSourceTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def test_official_candidate_origin_is_scoped_to_each_exact_tag(self):
        for version in ('3.56.0', '3.57.0', '3.57.1'):
            entry, _ = upstream_release_notes(version)
            origin = dict(repository='OpenVSP/OpenVSP', base_commit=entry['upstream_sha'],
                          source_kind='version-tag', source_ref='refs/tags/' + entry['upstream_tag'])
            guard.check_release_origin(version, origin)
            guard.check_release_origin(version, dict(origin, source_ref=entry['upstream_tag']))
            other = '3.57.1' if version == '3.57.0' else '3.57.0'
            for key, value in (('repository', 'fork/OpenVSP'), ('source_kind', 'development-snapshot'),
                               ('source_ref', 'refs/heads/main'), ('source_ref', 'refs/tags/OpenVSP_' + other),
                               ('base_commit', guard.RELEASE_BASES[other]), ('base_commit', None)):
                with self.subTest(version=version, field=key), self.assertRaisesRegex(SystemExit, key):
                    guard.check_release_origin(version, dict(origin, **{key: value}))

    def test_five_models_are_exact_even_if_source_lists_an_extra_one(self):
        source = guard.ROOT / 'examples/Complete_Aircraft'
        names = ['examples/Complete_Aircraft/' + name for name in guard.AIRSHOW_356_MODELS]
        with ZipFile(self.root / 'models.zip', 'w') as archive:
            for name in guard.AIRSHOW_356_MODELS:
                archive.write(source / name, 'pkg/Official_Examples/Complete_Aircraft/' + name)
            for version in guard.AIRSHOW_VERSIONS:
                check_packaged_models(archive, version, names)
            extra = 'Complete_Aircraft/extra.vsp3'
            archive.writestr('pkg/Official_Examples/' + extra, b'unknown')
            with self.assertRaisesRegex(ValueError, 'five reviewed'):
                check_packaged_models(archive, '3.57.1', names + ['examples/' + extra])

    def test_models_with_changed_bytes_are_rejected(self):
        for name in guard.AIRSHOW_356_MODELS:
            (self.root / name).write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'bytes differ'):
            guard.check_source_models(self.root)

    def test_357_requires_its_own_source_and_font_license(self):
        with ZipFile(self.root / 'notices.zip', 'w') as archive:
            for version in guard.PACKAGE_357_VERSIONS:
                self.assertIn(f'docs/upstream-release-notes/{version}.md', guard.package_357_sources(version))
                self.assertIn('licenses/dejavu/LICENSE', graphics_notices(archive, 'pkg/', version))
            archive.writestr('pkg/licenses/openaxis/LICENSE', b'notice')
            with self.assertRaisesRegex(ValueError, 'LEGAL.md'):
                graphics_notices(archive, 'pkg/', '3.57.0')

    def test_generated_identity_requires_one_positive_revision_and_matching_about(self):
        cmake = self.root / 'src/CMakeLists.txt'
        about = self.root / 'src/gui_and_draw/MainVSPScreen.cpp'
        header = self.root / 'src/vsp/main.h.in'
        for path in (about, header):
            path.parent.mkdir(parents=True)
        header.write_text('#define VSP_ZH_VERSION "@VSP_ZH_VERSION@"')
        about.write_text('VSPVERSION4, VSP_ZH_VERSION')
        template = ('SET( VSP_ZH_VERSION "${VSPVER_MAJOR}.${VSPVER_MINOR}.${VSPVER_PATCH}-zh-CN.rc.${VSP_ZH_RC}" )\n'
                    'SET( CPACK_PACKAGE_VERSION "${VSP_ZH_VERSION}" )\n')
        with patch.object(guard, 'ROOT', self.root):
            for revision in ('', 'SET( VSP_ZH_RC 03 )\n', 'SET( VSP_ZH_RC 3 )\n' * 2):
                cmake.write_text(revision + template)
                with self.assertRaisesRegex(SystemExit, 'VSP_ZH_RC'):
                    guard.localized_identity('3.57.1', about.read_text())
            cmake.write_text('SET( VSP_ZH_RC 3 )\n' + template)
            self.assertEqual(guard.localized_identity('3.57.1', about.read_text()), '3.57.1-zh-CN.rc.3')
            about.write_text('VSPVERSION4')
            with self.assertRaisesRegex(SystemExit, 'MainVSPScreen'):
                guard.localized_identity('3.57.1', about.read_text())
