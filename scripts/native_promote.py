#!/usr/bin/env python3
"""Promote the original, GUI-reviewed artifact bytes without rebuilding anything."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from urllib.parse import quote
import zipfile

from backfill_verify import digest
from native_plan import (RELEASES, asset_name, family_revision, next_public_tag,
                         platforms_for, previous_delivery, validate_inputs)
from native_release import GitHub, publish, validate_gui_review, validate_report, verify_manifest
from upstream_release_notes import upstream_release_notes


def release_catalog(api):
    """Read every Release page and fail closed on incomplete or ambiguous metadata."""
    releases, identities, tags, page = [], set(), set(), 1
    while True:
        rows = api(f'releases?per_page=100&page={page}')
        if not isinstance(rows, list) or len(rows) > 100:
            raise ValueError('Malformed Release catalog page')
        for release in rows:
            if (not isinstance(release, dict)
                    or type(release.get('id')) is not int or release['id'] < 1
                    or not isinstance(release.get('tag_name'), str) or not release['tag_name']
                    or type(release.get('draft')) is not bool
                    or type(release.get('prerelease')) is not bool):
                raise ValueError('Malformed Release catalog entry')
            if release['id'] in identities or release['tag_name'] in tags:
                raise ValueError('Duplicate Release identity or tag across catalog pages')
            identities.add(release['id'])
            tags.add(release['tag_name'])
            releases.append(release)
        if len(rows) < 100:
            return releases
        page += 1


def require_api_ancestor(api, ancestor, source_sha):
    comparison = api(f'compare/{ancestor}...{source_sha}?per_page=1')
    if not isinstance(comparison, dict):
        raise ValueError('Malformed family ancestry comparison')
    status, ahead, behind = (comparison.get(key) for key in ('status', 'ahead_by', 'behind_by'))
    base, merge_base = (comparison.get(key) for key in ('base_commit', 'merge_base_commit'))
    if (status not in ('ahead', 'identical')
            or type(ahead) is not int or ahead < 0 or type(behind) is not int or behind != 0
            or (status == 'identical') != (ahead == 0)
            or (status == 'identical') != (ancestor == source_sha)
            or not isinstance(base, dict) or base.get('sha') != ancestor
            or not isinstance(merge_base, dict) or merge_base.get('sha') != ancestor):
        raise ValueError('Source must descend from the latest release in its version family')


def validate_promotion_source(api, source_sha, tag):
    version = validate_inputs(source_sha, tag)
    revision = family_revision(tag, version)
    releases = release_catalog(api)
    target = next((release for release in releases if release['tag_name'] == tag), None)
    if target and (not target['draft'] or not target['prerelease']
                   or target.get('target_commitish') != source_sha):
        raise ValueError('Existing target must be an unpublished same-source prerelease draft')
    ref = api('git/ref/tags/' + quote(tag, safe=''), missing=True)
    if ref is not None:
        obj = ref.get('object') if isinstance(ref, dict) else None
        if not isinstance(obj, dict) or obj.get('type') != 'commit' or obj.get('sha') != source_sha:
            raise ValueError('Existing target tag does not match the exact source')
    elif target:
        raise ValueError('Existing draft has lost its source tag')
    published = [(family_revision(release['tag_name'], version), release['tag_name'])
                 for release in releases if not release['draft']]
    published = [(number, name) for number, name in published if number is not None]
    _, baseline_tag, baseline_sha = next(row for row in RELEASES if row[0] == version)
    # 草稿和孤立标签都不占用公开序号。公开基线必须仍在目录中。
    baseline_revision = family_revision(baseline_tag, version)
    if baseline_revision and (baseline_revision, baseline_tag) not in published:
        raise ValueError('Pinned family release is missing from the public catalog')
    ancestors = {baseline_sha}
    latest_revision, latest_tag = max(published, default=(0, None))
    if revision != latest_revision + 1:
        raise ValueError('new_tag must increment the latest published family revision by one')
    if latest_tag:
        commit = api('commits/' + quote('refs/tags/' + latest_tag, safe=''))
        sha = commit.get('sha') if isinstance(commit, dict) else None
        if not isinstance(sha, str) or not re.fullmatch(r'[0-9a-f]{40}', sha):
            raise ValueError('Latest family release has no valid source commit')
        if latest_tag == baseline_tag and sha != baseline_sha:
            raise ValueError('Published family tag differs from its pinned commit')
        ancestors.add(sha)
    if next_public_tag(version):
        # 草稿写入前和公开前均重新核对上次真实交付，不能用同族旧测试包替代。
        previous_tag, previous_sha = previous_delivery(version)
        previous_version = previous_tag.split('-')[0]
        prior = [r for r in releases if not r['draft'] and family_revision(r['tag_name'], previous_version)]
        previous = max(prior, key=lambda r: family_revision(r['tag_name'], previous_version), default=None)
        if (not previous or previous['tag_name'] != previous_tag or not previous['prerelease']
                or previous.get('target_commitish') != previous_sha
                or api('commits/' + quote('refs/tags/' + previous_tag, safe='')).get('sha') != previous_sha):
            raise ValueError('上一实交的公开记录、标签或源码不符')
        ancestors.update((previous_sha, upstream_release_notes(version)[0]['upstream_sha']))
    for ancestor in sorted(ancestors):
        require_api_ancestor(api, ancestor, source_sha)


class FamilyGuardedClient:
    """Keep the existing add-only publisher, with a fresh gate at its final PATCH."""
    def __init__(self, client, source_sha, tag):
        self.client, self.source_sha, self.tag = client, source_sha, tag
        self.repository = client.repository

    def api(self, path, method='GET', data=None, missing=False):
        if (method == 'PATCH' and path.startswith('releases/')
                and isinstance(data, dict) and data.get('draft') is False):
            validate_promotion_source(self.client.api, self.source_sha, self.tag)
        return self.client.api(path, method, data, missing)

    def upload(self, release, path):
        return self.client.upload(release, path)

    def download(self, asset, path):
        return self.client.download(asset, path)


def publish_with_family_guard(client, directory, source_sha, tag, review):
    validate_promotion_source(client.api, source_sha, tag)
    latest = client.api('releases/latest')['tag_name']
    result = publish(FamilyGuardedClient(client, source_sha, tag), directory, source_sha, tag, review=review)
    if client.api('releases/latest')['tag_name'] != latest:
        raise ValueError('Stable Latest changed during publication; manual review required')
    return result


def paginated(api, path, key):
    rows, page = [], 1
    separator = '&' if '?' in path else '?'
    while True:
        result = api(f'{path}{separator}per_page=100&page={page}')[key]
        rows.extend(result)
        if len(result) < 100:
            return rows
        page += 1


def validate_run(run, jobs, repository):
    if (run.get('repository', {}).get('full_name') != repository
            or run.get('path') != '.github/workflows/native-prerelease.yml'
            or run.get('head_branch') != 'main'
            or run.get('event') != 'workflow_dispatch'
            or run.get('status') != 'completed' or run.get('conclusion') != 'success'
            or not re.fullmatch(r'[0-9a-f]{40}', run.get('head_sha', ''))):
        raise ValueError('Original build must be a completed successful native prerelease run in this repository')
    return run['head_sha']


def latest_jobs(jobs, run_id, workflow_sha, run_attempt):
    """Keep each named job's latest attempt, including successful non-rerun jobs."""
    if type(run_attempt) is not int or run_attempt < 1:
        raise ValueError('Original build has no valid run attempt')
    selected, identities, job_ids = {}, set(), set()
    for job in jobs:
        name, attempt, job_id = job.get('name'), job.get('run_attempt'), job.get('id')
        if (not isinstance(name, str) or not name
                or type(attempt) is not int or not 1 <= attempt <= run_attempt
                or type(job_id) is not int or job_id < 1
                or str(job.get('run_id')) != str(run_id)
                or job.get('head_sha') != workflow_sha):
            raise ValueError('Job provenance differs from the original build')
        identity = (name, attempt)
        if identity in identities or job_id in job_ids:
            raise ValueError('Duplicate job identity in original build history')
        identities.add(identity)
        job_ids.add(job_id)
        if name not in selected or attempt > selected[name]['run_attempt']:
            selected[name] = job
    if not any(job['run_attempt'] == run_attempt for job in selected.values()):
        raise ValueError('Original build job history is missing its latest attempt')
    return [selected[name] for name in sorted(selected)]


def validate_jobs(jobs, version):
    expected = {f'{version} / {p["platform"]}' for p in platforms_for(version)} | {'regression', 'plan', 'assemble'}
    for name in expected:
        matching = [job for job in jobs if job.get('name') == name]
        if (len(matching) != 1 or matching[0].get('status') != 'completed'
                or matching[0].get('conclusion') != 'success'):
            raise ValueError('Original native job is missing, duplicated or unsuccessful: ' + name)


def artifact_record(artifacts, name):
    found = [a for a in artifacts if a.get('name') == name and not a.get('expired')]
    if len(found) != 1 or not re.fullmatch(r'sha256:[0-9a-f]{64}', (found[0].get('digest') or '')):
        raise ValueError('Missing, expired, ambiguous or unverifiable artifact: ' + name)
    return found[0]


def extract_artifact(archive, destination, expected_names):
    destination.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive) as z:
        files = [i for i in z.infolist() if not i.is_dir()]
        names = [i.filename for i in files]
        if len(names) != len(set(names)) or set(names) != set(expected_names):
            raise ValueError('Artifact contents do not match the exact expected filenames')
        for info in files:
            if '/' in info.filename or '\\' in info.filename or info.filename in ('.', '..'):
                raise ValueError('Unsafe artifact filename')
            with z.open(info) as source, (destination / info.filename).open('wb') as target:
                shutil.copyfileobj(source, target)
        if z.testzip():
            raise ValueError('Artifact ZIP CRC failed')


def validate_evidence(evidence, directory, source_sha, tag, run_id, workflow_sha):
    version = validate_inputs(source_sha, tag)
    exact = dict(schema=1, source_sha=source_sha, tag=tag, run_id=str(run_id), workflow_sha=workflow_sha,
                 manifest_sha256=digest(directory / 'SHA256SUMS.txt'))
    if any(evidence.get(k) != value for k, value in exact.items()):
        raise ValueError('Original build evidence identity or manifest mismatch')
    reports = evidence.get('reports', [])
    if len(reports) != len(platforms_for(version)):
        raise ValueError('Evidence must include all five native reports')
    seen = set()
    for report in reports:
        package = directory / asset_name(version, report.get('platform'))
        native_platform = validate_report(report, package, source_sha, tag, run_id, workflow_sha)
        if native_platform in seen:
            raise ValueError('Duplicate native report in original evidence')
        seen.add(native_platform)
    verify_manifest(directory, version)


def download_artifact(client, artifact, path):
    with path.open('wb') as target:
        subprocess.run(['gh', 'api', f'repos/{client.repository}/actions/artifacts/{artifact["id"]}/zip'],
                       check=True, stdout=target)
    if 'sha256:' + digest(path) != artifact['digest']:
        raise ValueError('Artifact transport digest mismatch')


def main():
    if os.environ.get('GITHUB_REF') != 'refs/heads/main':
        raise ValueError('Promotion requires the reviewed main workflow')
    source, tag = os.environ['SOURCE_SHA'], os.environ['NEW_TAG']
    version = validate_inputs(source, tag)
    run_id = os.environ['BUILD_RUN_ID']
    if not run_id.isdecimal():
        raise ValueError('build_run_id must be numeric')
    client = GitHub(os.environ['GITHUB_REPOSITORY'])
    run = client.api(f'actions/runs/{run_id}')
    # GitHub's default filter=latest can omit earlier successful jobs when only
    # failed jobs were rerun. Read all history, but never fall back from a later
    # unsuccessful attempt to an earlier success.
    history = paginated(client.api, f'actions/runs/{run_id}/jobs?filter=all', 'jobs')
    workflow_sha = validate_run(run, history, client.repository)
    if str(run.get('id')) != run_id:
        raise ValueError('Unexpected build run ID')
    # main 可在目视期间前进，构建工具必须仍在晋级历史上。原包证据绑定原构建提交。
    promotion_sha = os.environ['GITHUB_SHA']
    if next_public_tag(version) and workflow_sha != source:
        raise ValueError('原构建必须使用同一 main 提交的工具与源码')
    if workflow_sha != promotion_sha:
        require_api_ancestor(client.api, workflow_sha, promotion_sha)
    jobs = latest_jobs(history, run_id, workflow_sha, run.get('run_attempt'))
    validate_jobs(jobs, version)
    artifacts = paginated(client.api, f'actions/runs/{run_id}/artifacts', 'artifacts')
    workspace = Path('promotion-work'); workspace.mkdir()
    directory = workspace / 'public-assets'
    expected = {asset_name(version, p['platform']) for p in platforms_for(version)} | {'SHA256SUMS.txt'}
    for name, destination, names in (
        ('native-release-assets', directory, expected),
        ('native-release-evidence', workspace / 'evidence', {'release-evidence.json'}),
    ):
        artifact = artifact_record(artifacts, name)
        archive = workspace / (name + '.zip')
        download_artifact(client, artifact, archive)
        extract_artifact(archive, destination, names)
    report_file = workspace / 'evidence/release-evidence.json'
    evidence = json.loads(report_file.read_bytes())
    validate_evidence(evidence, directory, source, tag, run_id, workflow_sha)
    review = dict(manifest_sha256=os.environ['MANIFEST_SHA256'], linux_gui_sha256=os.environ['LINUX_GUI_SHA256'],
                  validation_note=os.environ['VALIDATION_NOTE'])
    validate_gui_review(directory, version, review)
    # User-provided review details remain CI-only, separate from public assets.
    # 原始汇总报告没有尝试次数。只从已核对的 GitHub 运行取值，不加表单输入。
    review.update(build_run_id=run_id, run_attempt=run['run_attempt'], evidence_sha256=digest(report_file))
    record = dict(source_sha=source, tag=tag, workflow_sha=workflow_sha,
                  promotion_sha=promotion_sha,
                  build_jobs=[dict(name=job['name'], id=job['id'], run_attempt=job['run_attempt'])
                              for job in jobs], **review)
    Path('gui-review.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    result = publish_with_family_guard(client, directory, source, tag, review=review)
    print('Original reviewed artifacts published without rebuilding: ' + result['html_url'])


if __name__ == '__main__':
    main()
