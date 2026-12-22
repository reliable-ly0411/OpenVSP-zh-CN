"""Complete licensed upstream text and downstream release presentation contracts."""
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from native_plan import asset_name, platforms_for
from native_release import release_body
from upstream_release_notes import NOTES, upstream_release_notes


VERSIONS = ('3.51.2', '3.51.3', '3.53.0', '3.54.0', '3.55.0')


class UpstreamReleaseNotesTests(unittest.TestCase):
    def test_modern_families_keep_source_text_without_legacy_claims(self):
        for version, revision in (('3.56.0', 45), ('3.57.0', 3), ('3.57.1', 3)):
            tag = f'{version}-zh-CN.rc.{revision}'
            entry, original = upstream_release_notes(version)
            body = release_body(tag, 'a' * 40, 'example/repo')
            self.assertIn(original, body)
            self.assertIn(entry['source_url'], body)
            self.assertIn(entry['announcement_url'] or entry['download_url'], body)
            self.assertEqual('独立公告尚未核实' in body, version == '3.57.1')
            self.assertEqual('未解释的崩溃' in body, version == '3.56.0')
            self.assertIn('五份社区整机', body)
            self.assertEqual('待确认，阻塞发布' in body, version == '3.56.0')
            self.assertEqual('Windows 内嵌窗口' in body, version == '3.57.1')
            self.assertNotIn('vsp-zh-CN', body.split('## 上游版本说明')[0])
            self.assertIn('待目视', body)
            self.assertNotIn('rc.3 新增', body)
            self.assertNotIn('八个整机', body)
            self.assertNotIn(']()', body)
            for target in platforms_for(version):
                self.assertIn(asset_name(version, target['platform']), body)

    def test_only_3571_uses_reviewed_download_page_without_announcement(self):
        with tempfile.TemporaryDirectory() as temporary:
            copied = Path(temporary) / 'notes'
            shutil.copytree(NOTES, copied)
            path = copied / 'sources.json'
            original = path.read_text(encoding='utf-8')
            versions = json.loads(original)['versions']
            for version in versions.keys() - {'3.57.1'}:
                with self.subTest(version=version):
                    data = json.loads(original)
                    data['versions'][version].update(announcement_url='', announcement_status='unconfirmed',
                                                     download_url='https://openvsp.org/download_old.php')
                    path.write_text(json.dumps(data), encoding='utf-8')
                    with self.assertRaises(ValueError):
                        upstream_release_notes(version, copied)
            for field, value in (('announcement_url', versions['3.57.0']['announcement_url']),
                                 ('announcement_status', 'confirmed'), ('download_url', 'https://example.invalid/')):
                with self.subTest(field=field):
                    data = json.loads(original)
                    data['versions']['3.57.1'][field] = value
                    path.write_text(json.dumps(data), encoding='utf-8')
                    with self.assertRaises(ValueError):
                        upstream_release_notes('3.57.1', copied)

    def test_local_changelog_retains_the_exact_reviewed_sections(self):
        changelog = (NOTES.parents[1] / 'CHANGELOG.md').read_bytes().replace(b'\r\n', b'\n')
        version = json.loads((NOTES.parents[1] / '.github/upstream.json').read_text())['version']
        for reviewed in ('3.56.0', '3.57.0', '3.57.1'):
            header = f'# [OpenVSP {reviewed}]'.encode()
            if reviewed != version and header not in changelog:
                continue
            start = changelog.index(header)
            end = changelog.index(b'# [OpenVSP ', start + 1)
            self.assertEqual(upstream_release_notes(reviewed)[1].encode(), changelog[start:end])

    def test_every_family_keeps_the_exact_complete_section(self):
        for version in VERSIONS:
            with self.subTest(version=version):
                entry, original = upstream_release_notes(version)
                body = release_body(version + '-zh-CN.rc.2', 'a' * 40, 'example/repo', True)
                self.assertIn(original, body)
                self.assertEqual(hashlib.sha256(original.encode()).hexdigest(), entry['section_sha256'])
                self.assertIn(entry['source_url'], body)
                self.assertIn(entry['announcement_url'], body)
                self.assertIn(entry['license_url'], body)
                self.assertIn('没有 GitHub Release', body)
                self.assertIn('上游作者原文', body)
                self.assertIn('社区模型', body)
                self.assertIn(version + '-zh-CN.rc.2', body)
                for platform in platforms_for(version):
                    self.assertIn(asset_name(version, platform['platform']), body)

    def test_mutation_truncation_and_wrong_version_fail_closed(self):
        with tempfile.TemporaryDirectory() as temporary:
            copied = Path(temporary) / 'notes'
            shutil.copytree(NOTES, copied)
            path = copied / '3.55.0.md'
            original = path.read_bytes()
            for raw in (original[:-1], original.replace(b'Features:', b'Features?'), b'# summary only\n'):
                path.write_bytes(raw)
                with self.assertRaises(ValueError):
                    upstream_release_notes('3.55.0', copied)
            for version in ('3.57.2', '../3.55.0', '3.55.0/other', '3.55.0\n'):
                with self.assertRaises(ValueError):
                    upstream_release_notes(version, copied)

    def test_source_commit_and_license_identity_are_not_arbitrary_urls(self):
        with tempfile.TemporaryDirectory() as temporary:
            copied = Path(temporary) / 'notes'
            shutil.copytree(NOTES, copied)
            path = copied / 'sources.json'
            original = path.read_text()
            for field, value in (('upstream_sha', 'main'), ('source_url', 'https://example.invalid/CHANGELOG.md'),
                                 ('license_url', 'https://example.invalid/LICENSE'),
                                 ('announcement_url', 'https://example.invalid/announcement')):
                catalog = json.loads(original)
                catalog['versions']['3.55.0'][field] = value
                path.write_text(json.dumps(catalog))
                with self.assertRaises(ValueError):
                    upstream_release_notes('3.55.0', copied)

    def test_rc1_text_does_not_claim_later_product_fixes(self):
        for version in VERSIONS:
            old = release_body(version + '-zh-CN.rc.1', 'a' * 40, 'example/repo', True)
            new = release_body(version + '-zh-CN.rc.2', 'a' * 40, 'example/repo', True)
            self.assertNotIn('rc.2 新增', old)
            self.assertIn('rc.2 新增', new)
            local = new.split('## 上游版本说明')[0]
            self.assertNotIn('Codex-AI', local)
            if version in ('3.54.0', '3.55.0'):
                self.assertIn('分割与缝合', local)
            else:
                self.assertNotIn('分割与缝合', local)

    def test_actual_platform_differences_and_gui_limits_are_explicit(self):
        for version in VERSIONS:
            body = release_body(version + '-zh-CN.rc.2', 'a' * 40, 'example/repo', True)
            self.assertIn('`.deb`', body)
            self.assertIn('便携 ZIP', body)
            self.assertIn('GUI 未作同范围人工验收', body)
            self.assertIn('ad-hoc', body)
            self.assertIn('尚未公证', body)
            if version in ('3.54.0', '3.55.0'):
                self.assertIn('官方此版本 ARM64 下载名使用 macOS 15', body)
            if version == '3.51.2':
                self.assertIn('尚未接续该官方标签的 Git 祖先', body)
        pending = release_body('3.55.0-zh-CN.rc.2', 'a' * 40, 'example/repo')
        self.assertIn('待目视', pending)
        self.assertNotIn('已人工抽查', pending)

    def test_release_links_reject_untrusted_repository_shape(self):
        for repository in ('example/repo?q=1', 'example/repo/other', 'https://example.com', 'a\nb/c'):
            with self.assertRaises(ValueError):
                release_body('3.55.0-zh-CN.rc.2', 'a' * 40, repository)


if __name__ == '__main__':
    unittest.main()
