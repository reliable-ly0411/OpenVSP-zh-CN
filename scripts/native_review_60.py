"""只读复核 #60 的四份原生包。只用程序自带窗口导出，不访问用户桌面。"""
import json
import os
from pathlib import Path
import platform
import sys

from backfill_verify import digest
import native_gui
# 兼容已归档的 #60 只读回验脚本。
from native_gui import WING, snapshots
from native_plan import asset_name, platforms_for
from native_promote import (artifact_record, download_artifact, extract_artifact,
                            latest_jobs, paginated, validate_jobs, validate_run)
from native_release import GitHub, validate_report

REPO = native_gui.REPO
RUN = 50823971176
SOURCE = 'e38f8956ca2d58c12dcbb24761c423829cdacb01'
VERSION = '3.56.0'
TAG = '3.56.0-zh-CN.rc.44'
MANIFEST = 'b412b3373ae525269d398d3131194c4a77b8575f308701296ff23a8e6e09c480'
# 固定出自同次运行的外层工件。每台只下载对应平台和汇总报告，不接收任意 URL 或包名。
EVIDENCE = (17450784901, 'cfcaae248d8ab846457cce0590cf1180275d805a13aca455508502c590bd37d8')
PACKAGES = {
    'ubuntu-24.04-arm': (17450105446, 'bd5baa5961ea6de47e89ff4e2bfbe45465adfc0057ebe87213678a45ce0bce30'),
    'windows-2022': (17450851018, 'bf541ff3d8998abeb7899c8c47cae11043846176f2ce28357dabb02b9563e3d9'),
    'macos-15': (17448324140, 'd82d70053f826be58a4b86cdbf4685be0bd7628a3e336aa20931aa86617dfe7c'),
    'macos-15-intel': (17451199368, '59cfebb5bcb4c345d82ec39bf9e7f48fdec333143b428600bda0101b45d5d09e'),
}


def host_target(runner):
    if runner not in PACKAGES:
        raise ValueError('Unsupported build 60 target')
    return native_gui.host_target(runner, VERSION)


def original_artifacts(run, jobs, artifacts, target):
    if (validate_run(run, jobs, REPO) != SOURCE or run['id'] != RUN
            or run['workflow_id'] != 389383519 or run['run_number'] != 60 or run['run_attempt'] != 1):
        raise ValueError('Expected original build 60, attempt 1')
    selected = latest_jobs(jobs, RUN, SOURCE, 1)
    validate_jobs(selected, VERSION)
    job, = [j for j in selected if j['name'] == VERSION + ' / ' + target['platform']]
    if len(selected) != 8 or job['labels'] != [target['runner']]:
        raise ValueError('Original job or runner mismatch')
    verified = []
    for name, (identity, sha) in [('native-release-evidence', EVIDENCE),
                                  ('native-package-' + target['platform'], PACKAGES[target['runner']])]:
        item = artifact_record(artifacts, name)
        owner = item['workflow_run']
        if (item['id'] != identity or item['digest'] != 'sha256:' + sha
                or owner['id'] != RUN or owner['head_sha'] != SOURCE or owner['head_branch'] != 'main'
                or owner['repository_id'] != 1329555580 or owner['head_repository_id'] != 1329555580):
            raise ValueError('Unexpected original artifact identity')
        verified.append(item)
    return job['id'], verified


def fetch(target, incoming):
    client = GitHub(REPO)
    path = f'actions/runs/{RUN}'
    job, items = original_artifacts(client.api(path),
                                    paginated(client.api, path + '/jobs?filter=all', 'jobs'),
                                    paginated(client.api, path + '/artifacts', 'artifacts'), target)
    incoming.mkdir()
    for item in items:
        download_artifact(client, item, incoming / f"{item['id']}.zip")
    return job


def unpack(target, incoming, work):
    # 在不带下载令牌的新步骤中再次按固定摘要核准字节，再读取 ZIP 和原始报告。
    name = asset_name(VERSION, target['platform'])
    files = {name, 'verification.json'}
    if target['runner'].startswith('macos'):
        files.add('toolchain.json')
    for (identity, sha), expected in [(EVIDENCE, {'release-evidence.json'}), (PACKAGES[target['runner']], files)]:
        archive = incoming / f'{identity}.zip'
        if digest(archive) != sha:
            raise ValueError('Downloaded archive differs from build 60')
        extract_artifact(archive, work, expected)
    evidence = json.loads((work / 'release-evidence.json').read_bytes())
    report = json.loads((work / 'verification.json').read_bytes())
    exact = dict(schema=1, run_id=str(RUN), source_sha=SOURCE, workflow_sha=SOURCE,
                 tag=TAG, manifest_sha256=MANIFEST)
    package = work / name
    if (any(evidence.get(k) != v for k, v in exact.items()) or len(evidence['reports']) != 5
            or evidence['reports'].count(report) != 1
            or validate_report(report, package, SOURCE, TAG, RUN, SOURCE) != target['platform']):
        raise ValueError('Original package and aggregate report disagree')
    return native_gui.extract_verified(package, work), report


def main():
    phase, = sys.argv[1:]
    target = host_target(os.environ['REVIEW_RUNNER'])
    incoming, work, review = map(Path, ('incoming', 'work', 'review'))
    review.mkdir(exist_ok=True)
    path = review / 'status.json'
    status = dict(build_run_id=RUN, source_sha=SOURCE, tag=TAG, manifest_sha256=MANIFEST,
                  artifact_id=PACKAGES[target['runner']][0], evidence_id=EVIDENCE[0],
                  review_sha=os.environ['GITHUB_SHA'], review_run=os.environ['GITHUB_RUN_ID'],
                  attempt=os.environ['GITHUB_RUN_ATTEMPT'], target=target['platform'],
                  runner=target['runner'], host=platform.platform(), machine=platform.machine(),
                  manual_visual_review='pending')
    try:
        if phase == 'fetch':
            status['phase'] = 'fetch'
            status['build_job_id'] = fetch(target, incoming)
            status['phase'] = 'downloaded'
        elif phase == 'check' and not os.environ.get('GH_TOKEN'):
            status['build_job_id'] = json.loads(path.read_bytes())['build_job_id']
            status['phase'] = 'verify'
            work.mkdir()
            root, report = unpack(target, incoming, work)
            status.update(archive=report['archive'], sha256=report['sha256'], phase='exercise')
            native_gui.exercise(root, work, review, status, VERSION, TAG)
            status['phase'] = 'captured'
        else:
            raise ValueError('Use separate fetch and credential-free check steps')
    finally:
        native_gui.save_status(review, status)


if __name__ == '__main__':
    main()
