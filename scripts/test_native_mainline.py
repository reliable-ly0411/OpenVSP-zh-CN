"""单主线构建与晋级回归。Git 输出和 GitHub 均为内存样本，不创建实际引用。"""
import os
from pathlib import Path
import unittest
from unittest.mock import patch

import native_plan as plan
import native_promote
import native_release


class MainlineTests(unittest.TestCase):
    def setUp(self):
        # 复现首次接续 3.56.0 时的第一父链。
        self.tag, self.previous = '3.55.0-zh-CN.rc.3', 'c3792211f02f0d25620b3ca72ab1a8c8ef60da89'
        self.start = plan.MAIN_BEFORE_INTEGRATION
        self.family = plan.INITIAL_FAMILIES[0][2]
        self.official = plan.upstream_release_notes('3.56.0')[0]['upstream_sha']
        self.head = 'a' * 40
        self.join = 'b' * 40
        self.chain = [f'{self.start} {self.previous}', f'{self.join} {self.start} {self.family}',
                      f'{self.head} {self.join}']
        self.refs = {f'refs/tags/{self.tag}^{{commit}}': self.previous,
                     'refs/remotes/origin/main': self.head}
        self.trees = {self.previous: 'old', self.start: 'main', self.family: 'family',
                      self.join: 'integrated', self.head: 'final'}
        self.bases = {(self.family, self.join): self.family, (self.family, self.start): self.official,
                      (self.official, self.join): self.official, (self.official, self.start): self.official,
                      (self.start, self.family): self.official}
        env = patch.dict(os.environ, GITHUB_ACTIONS='false')
        env.start()
        self.addCleanup(env.stop)

    def git(self, command, *args):
        if command == 'rev-parse':
            ref, = args
            return self.trees[ref[:-4]] if ref.endswith(':src') else self.refs[ref]
        if command == 'merge-base':
            return self.bases[args]
        self.assertEqual((command, *args), ('log', '--first-parent', '--reverse',
                                           '--format=%H %P', self.previous + '..' + self.head))
        return '\n'.join(self.chain)

    def validate(self):
        with patch.object(plan, 'LAST_DELIVERY', (self.tag, self.previous)):
            plan.check_mainline(self.git, '3.56.0', self.head, self.family, self.official)

    def test_previous_release_is_on_first_parent_of_frozen_main(self):
        self.validate()
        with patch.dict(os.environ, GITHUB_ACTIONS='true', GITHUB_REF='refs/heads/main', GITHUB_SHA=self.head):
            self.validate()
            os.environ['GITHUB_SHA'] = self.family
            with self.assertRaisesRegex(ValueError, '冻结'):
                self.validate()
        self.refs[f'refs/tags/{self.tag}^{{commit}}'] = self.family
        with self.assertRaisesRegex(ValueError, '实交标签'):
            self.validate()

    def test_side_parent_and_replaced_main_are_rejected(self):
        self.chain[0] = f'{self.start} {self.family} {self.previous}'
        with self.assertRaisesRegex(ValueError, '第一父链'):
            self.validate()
        self.chain[0] = f'{self.family} {self.previous}'
        with self.assertRaisesRegex(ValueError, '原汉化 main'):
            self.validate()

    def test_later_edit_does_not_hide_empty_join_or_tree_replacement(self):
        for parent, message in ((self.start, '空合并'), (self.family, '整树替换')):
            with self.subTest(parent=parent), self.assertRaisesRegex(ValueError, message):
                self.trees[self.join] = self.trees[parent]
                self.validate()
        self.trees[self.head] = self.trees[self.previous]
        with self.assertRaisesRegex(ValueError, '跨版'):
            self.validate()

    def test_same_family_uses_last_delivery_on_first_parent_without_replaying_merge(self):
        version, tag, self.previous = plan.DELIVERY_3571
        target = plan.next_public_tag(version)
        official = plan.upstream_release_notes(version)[0]['upstream_sha']
        # 同族引用已在 validate_source 核对。夹具只提供主线和第一父链，不提供第二份标签或源码树。
        self.chain = [f'{self.head} {self.previous}']
        plan.check_mainline(self.git, version, self.head, self.previous, official)
        self.chain = [f'{self.head} {self.family} {self.previous}']
        with self.assertRaisesRegex(ValueError, '第一父链'):
            plan.check_mainline(self.git, version, self.head, self.previous, official)
        stale = (version, tag, self.family)
        with patch.object(plan, 'LAST_DELIVERY', stale[1:]), patch.object(plan, 'RELEASES', plan.RELEASES + (stale,)), \
             self.assertRaisesRegex(ValueError, '回读登记'):
            plan.previous_delivery(version)
        with self.assertRaisesRegex(ValueError, '缺少本批原包复核'):
            native_release.publish(None, None, self.head, target)

    def test_previous_delivery_cannot_be_inferred_from_old_public_tests(self):
        for version, prior in [('3.57.0', '3.56.0'), ('3.57.1', '3.57.0')]:
            with self.subTest(version=version):
                old = next(row for row in plan.INITIAL_FAMILIES if row[0] == prior)
                with patch.object(plan, 'LAST_DELIVERY', old[1:]), self.assertRaisesRegex(ValueError, '旧测试包'):
                    plan.previous_delivery(version)
                # 仅内存模拟后续登记，真实代码不预分配下一版标签或 SHA。
                delivered = (prior, plan.next_public_tag(prior), self.head)
                renamed = (*delivered[:2], old[2])
                with patch.object(plan, 'LAST_DELIVERY', renamed[1:]), patch.object(plan, 'RELEASES', (renamed,)), \
                     self.assertRaisesRegex(ValueError, '旧测试包'):
                    plan.previous_delivery(version)
                records = tuple(delivered if row[0] == prior else row for row in plan.RELEASES)
                with patch.object(plan, 'LAST_DELIVERY', delivered[1:]), patch.object(plan, 'RELEASES', records):
                    self.assertEqual(plan.previous_delivery(version), delivered[1:])

    def test_official_tag_is_resolved_separately_from_localized_tags(self):
        entry = plan.upstream_release_notes('3.56.0')[0]
        ref = 'refs/tags/OpenVSP_3.56.0'
        with patch.object(plan.subprocess, 'check_output', return_value=self.official) as read:
            plan.check_official_tag(Path('source'), entry)
            read.assert_called_once_with(['git', '-C', 'source', 'rev-parse', ref + '^{commit}'], text=True)
            with patch.dict(os.environ, GITHUB_ACTIONS='true'):
                read.return_value = f'{self.head}\t{ref}\n{self.official}\t{ref}^{{}}\n'
                plan.check_official_tag(Path('source'), entry)
                self.assertIn('https://github.com/OpenVSP/OpenVSP.git', read.call_args.args[0])
                read.return_value = f'{self.head}\t{ref}\n'
                with self.assertRaisesRegex(ValueError, '官方版本标签'):
                    plan.check_official_tag(Path('source'), entry)

    def test_promotion_rejects_side_source_before_artifact_download(self):
        run = dict(id=10, repository={'full_name': 'example/repo'}, head_sha=self.head,
                   path='.github/workflows/native-prerelease.yml', head_branch='main',
                   event='workflow_dispatch', status='completed', conclusion='success')
        with patch.dict(os.environ, GITHUB_REF='refs/heads/main', GITHUB_SHA=self.head,
                        SOURCE_SHA=self.family, NEW_TAG=plan.next_public_tag('3.56.0'),
                        BUILD_RUN_ID='10', GITHUB_REPOSITORY='example/repo'), \
             patch.object(native_promote, 'GitHub') as github:
            github.return_value.repository = 'example/repo'
            github.return_value.api.side_effect = [run, {'jobs': []}]
            with self.assertRaisesRegex(ValueError, '同一 main'):
                native_promote.main()


if __name__ == '__main__':
    unittest.main()
