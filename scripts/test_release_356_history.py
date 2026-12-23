"""保留本族原有的公开基线、分叉和同号占位冲突回归。只使用离线样本。"""
import unittest
from unittest.mock import patch

import native_plan
import native_promote
from test_native_release import SOURCE
from test_workflow_policy import FamilyGitHubFixture


# 与公共计划分开固定历史事实，防止误用单平台 rc.42 或尚未接续的 rc.41。
PUBLISHED = '3.56.0-zh-CN.rc.44'
PINNED = '50a86dac0ce9985038f6c8c0da4a7166113ff51e'
NEXT = '3.56.0-zh-CN.rc.45'


def release(number, **changes):
    return dict(dict(id=number, tag_name=f'3.56.0-zh-CN.rc.{number}',
                     draft=False, prerelease=True), **changes)


class Release356HistoryTests(unittest.TestCase):
    @patch.object(native_plan, 'LAST_DELIVERY', (PUBLISHED, PINNED))
    def test_356_published_baseline_and_exact_successor(self):
        self.assertEqual([row for row in native_plan.RELEASES if row[0] == '3.56.0'],
                         [('3.56.0', PUBLISHED, PINNED)])
        self.assertEqual(native_plan.previous_delivery('3.57.0'), (PUBLISHED, PINNED))
        self.assertEqual(native_plan.next_public_tag('3.56.0'), NEXT)
        self.assertEqual(native_plan.validate_inputs(SOURCE, NEXT), '3.56.0')
        for number in (41, 42, 43, 44, 46):
            with self.subTest(number=number), self.assertRaisesRegex(ValueError, 'increment'):
                native_plan.validate_inputs(SOURCE, release(number)['tag_name'])

    # 单独检验本族序号和祖先，上一实交使用进入 3.56.0 时的真实记录。
    @patch.object(native_plan, 'LAST_DELIVERY', ('3.55.0-zh-CN.rc.3', 'c3792211f02f0d25620b3ca72ab1a8c8ef60da89'))
    def test_356_requires_current_public_baseline_and_exact_successor(self):
        client = FamilyGitHubFixture()
        client.catalog = [release(41), release(42), release(43)]
        with self.assertRaisesRegex(ValueError, 'public catalog'):
            native_promote.validate_promotion_source(client.api, SOURCE, NEXT)
        client.catalog.append(release(44))
        with self.assertRaisesRegex(ValueError, 'pinned commit'):
            native_promote.validate_promotion_source(client.api, SOURCE, NEXT)
        client.latest_sha = PINNED
        # 本族最新标签不能替代上一版实交。先验证缺记录和标签漂移均被拒绝。
        previous_tag, previous_sha = native_plan.LAST_DELIVERY
        with self.assertRaisesRegex(ValueError, '上一实交'):
            native_promote.validate_promotion_source(client.api, SOURCE, NEXT)
        client.catalog.append(release(3, tag_name=previous_tag, target_commitish=previous_sha))
        with self.assertRaisesRegex(ValueError, '上一实交'):
            native_promote.validate_promotion_source(client.api, SOURCE, NEXT)
        client.ref_shas['commits/refs%2Ftags%2F' + previous_tag] = previous_sha
        client.catalog.append(release(46, draft=True))
        native_promote.validate_promotion_source(client.api, SOURCE, NEXT)
        self.assertIn(('commits/refs%2Ftags%2F' + PUBLISHED, 'GET'), client.calls)
        for number in (41, 42, 43, 44, 46, 47):
            with self.subTest(number=number), self.assertRaisesRegex(ValueError, 'increment'):
                native_promote.validate_promotion_source(client.api, SOURCE, release(number)['tag_name'])
        official_sha = native_plan.upstream_release_notes('3.56.0')[0]['upstream_sha']
        for anchor in (PINNED, previous_sha, official_sha):
            with self.subTest(anchor=anchor):
                self.assertIn((f'compare/{anchor}...{SOURCE}?per_page=1', 'GET'), client.calls)
                client.comparisons[anchor] = {'status': 'diverged'}
                with self.assertRaisesRegex(ValueError, 'descend'):
                    native_promote.validate_promotion_source(client.api, SOURCE, NEXT)
                client.comparisons.clear()
        client.catalog[-1]['draft'] = False
        with self.assertRaisesRegex(ValueError, 'increment'):
            native_promote.validate_promotion_source(client.api, SOURCE, NEXT)
        self.assertEqual(client.writes, [])

    def test_356_conflicting_unpublished_placeholder_cannot_force_a_skip(self):
        client = FamilyGitHubFixture()
        client.catalog = [release(44)]
        client.latest_sha = PINNED
        client.ref = {'object': {'type': 'commit', 'sha': 'c' * 40}}
        with self.assertRaisesRegex(ValueError, 'exact source'):
            native_promote.validate_promotion_source(client.api, SOURCE, NEXT)
        client.catalog.append(release(45, draft=True, target_commitish='c' * 40))
        with self.assertRaisesRegex(ValueError, 'same-source'):
            native_promote.validate_promotion_source(client.api, SOURCE, NEXT)
        with self.assertRaisesRegex(ValueError, 'increment'):
            native_promote.validate_promotion_source(client.api, SOURCE, release(46)['tag_name'])
        self.assertEqual(client.writes, [])
