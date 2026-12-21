"""Complete licensed upstream text and downstream release presentation contracts."""
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from native_plan import PLATFORMS, asset_name
from native_release import release_body
from upstream_release_notes import NOTES, upstream_release_notes


VERSIONS = ('3.51.2', '3.51.3', '3.53.0', '3.54.0', '3.55.0')


class UpstreamReleaseNotesTests(unittest.TestCase):
    def test_357_notes_match_the_tagged_changelog(self):
        entry, original = upstream_release_notes('3.57.0')
        self.assertEqual(entry['upstream_sha'], 'fc634bd2a78fecacca834448ce028add1caad7ee')
        self.assertEqual(entry['announcement_url'],
                         'https://openvsp.org/blogs/announcements/2026/11/22/openvsp-3-57-0-released')
        # Windows 检出时只转换源 CHANGELOG 的行尾，归档保留原始 LF 和章节末尾空行。
        changelog = (NOTES.parents[1] / 'CHANGELOG.md').read_bytes().replace(b'\r\n', b'\n')
        start = changelog.index(b'# [OpenVSP 3.57.0]')
        end = changelog.index(b'# [OpenVSP ', start + 1)
        self.assertEqual(original.encode('utf-8'), changelog[start:end])

    def test_357_verification_is_scoped_to_the_candidate(self):
        for version in ('3.57.0',):
            tag = version + '-zh-CN.rc.2'
            source = 'a' * 40
            for reviewed in (False, True):
                with self.subTest(tag=tag, reviewed=reviewed):
                    body = release_body(tag, source, 'example/repo', reviewed)
                    intro = body.split('## 上游版本说明')[0]
                    for text in ('测试预发布', f'`{tag}` 章节', f'example/repo/blob/{source}/README_zh-CN.md',
                                 '本族 rc.1', '长路径', '机翼数值框', '开放网格', 'CompGeom', '平面切片',
                                 'Windows x64', 'Python 3.12', 'Windows/macOS Python 3.11', 'NumPy 1.26.4',
                                 'python -m pip install -r requirements.txt', 'SHA256SUMS.txt'):
                        self.assertIn(text, intro)
                    for text in ('已人工抽查', '未作同范围人工验收', '五个平台均经原生构建', '尚未公证'):
                        self.assertNotIn(text, intro)

    def test_357_preview_describes_only_this_family(self):
        tag = '3.57.0-zh-CN.rc.2'
        body = release_body(tag, 'a' * 40, 'example/repo')
        self.assertIn(upstream_release_notes('3.57.0')[1], body)
        intro = body.split('## 上游版本说明')[0]
        self.assertEqual(intro.count('OpenVSP-' + tag + '-'), 5)
        for item in ('45 页', '32 页', '13 页', 'DATCOM', '五份', '118 份', 'CC0', 'THIRD_PARTY_NOTICES.md'):
            self.assertIn(item, intro)
        for item in ('3.56.0', '未解释的崩溃', '八个整机', '3.51.x', 'macos-14-', 'Windows 中文 STL'):
            self.assertNotIn(item, intro)

    def test_356_notes_match_the_tagged_changelog(self):
        # 3.56.0 随官方源码保留章节末尾的空行。
        _, original = upstream_release_notes('3.56.0')
        changelog = (NOTES.parents[1] / 'CHANGELOG.md').read_text(encoding='utf-8')
        start = changelog.index('# [OpenVSP 3.56.0]')
        end = changelog.index('# [OpenVSP ', start + 1)
        self.assertEqual(original, changelog[start:end])
        body = release_body('3.56.0-zh-CN.rc.44', 'a' * 40, 'example/repo')
        self.assertIn(original, body)
        summary = body.split('## 上游版本说明')[0]
        self.assertIn('待确认，阻塞发布', summary)
        self.assertIn('待确认，阻塞发布', release_body('3.56.0-zh-CN.rc.44', 'a' * 40, 'example/repo', True))
        for needle in ('五份', 'CC0', '显示坐标轴', '显示边框', '矢量截图', '铰链限位',
                       '内置属性根集合', '起落架收放', '辅助几何', '三维向量 (VECTOR3D)', '吊舱长度说明',
                       'CompGeom 固定说明', '实际结果行仍待 GUI 复核', 'example/repo/commit/' + 'a' * 40,
                       'macos-15-ARM64', 'macos-15-intel-X64', '待目视'):
            self.assertIn(needle, summary)
        for needle in ('八个整机', 'CC BY-SA', 'Windows 中文 STL', 'rc.2 新增', 'rc.3 新增', 'macos-14-',
                       '相同 ZIP 基名', 'rc.45', '3.51.x', 'vsp-zh-CN'):
            self.assertNotIn(needle, summary)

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
                self.assertEqual('vsp-zh-CN' in body.split('## 上游版本说明')[0], version.startswith('3.51.'))
                self.assertIn(version + '-zh-CN.rc.2', body)
                for platform in PLATFORMS:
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
            for version in ('3.56.1', '../3.55.0', '3.55.0/other', '3.55.0\n'):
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
                                 ('announcement_url', 'https://example.invalid/announcement'),
                                 ('announcement_url', json.loads(original)['versions']['3.57.0']['announcement_url'])):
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
