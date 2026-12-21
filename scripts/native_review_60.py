"""只读复核 #60 的四份原生包。只用程序自带窗口导出，不访问用户桌面。"""
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import struct
import subprocess
import sys
import zipfile

from backfill_verify import digest
from native_plan import asset_name, platforms_for
from native_promote import (artifact_record, download_artifact, extract_artifact,
                            latest_jobs, paginated, validate_jobs, validate_run)
from native_release import GitHub, validate_report
from native_verify import BOUNDARY_MODEL_FILENAME, smoke_markers, verify_boundary_output

REPO = 'reliable-ly0411/OpenVSP-zh-CN'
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
WING = {'Wing_' + tab for tab in ('Gen', 'XForm', 'Mass', 'Sub', 'Plan', 'Sect',
                                  'Airfoil', 'Blending', 'Modify')}


def host_target(runner):
    if (runner not in PACKAGES or os.environ['GITHUB_REPOSITORY'] != REPO
            or os.environ['GITHUB_EVENT_NAME'] != 'workflow_dispatch'
            or os.environ['GITHUB_REF'] != 'refs/heads/main'
            or os.environ['RUNNER_ENVIRONMENT'] != 'github-hosted'):
        raise ValueError('Expected a manual hosted review on the localization main branch')
    target = next(t for t in platforms_for(VERSION) if t['runner'] == runner)
    system = {'ubuntu': 'Linux', 'windows': 'Windows', 'macos': 'Darwin'}[runner.split('-')[0]]
    machine = platform.machine().lower()
    arch = 'x86_64' if machine == 'amd64' else machine
    if (platform.system() != system or arch != target['arch']
            or os.environ['RUNNER_ARCH'] != ('X64' if arch == 'x86_64' else 'ARM64')):
        raise ValueError('Native system or CPU mismatch')
    return target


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
    root = work / package.stem
    with zipfile.ZipFile(package) as z:
        z.extractall(work)
        # zipfile 不还原执行位。仅还原原包已有的权限，不改原件或动态库。
        if os.name != 'nt':
            for info in z.infolist():
                mode = info.external_attr >> 16
                if not info.is_dir() and mode & 0o111:
                    (work / info.filename).chmod(mode & 0o777)
    return root.resolve(), report


def snapshots(folder, stems):
    expected = {stem + ext for stem in stems for ext in ('.png', '.eps')}
    seen = set()
    for line in (folder / 'snap_manifest.txt').read_text().splitlines():
        name, width, height = line.split('\t')
        if name not in expected or name in seen or min(int(width), int(height)) <= 0:
            raise ValueError('Invalid snapshot manifest')
        seen.add(name)
        with (folder / name).open('rb') as stream:
            header = stream.read(24)
            stream.seek(-12, os.SEEK_END)
            tail = stream.read()
        if name.endswith('.png'):
            if (not header.startswith(b'\x89PNG\r\n\x1a\n\0\0\0\rIHDR')
                    or tail != b'\0\0\0\0IEND\xae\x42\x60\x82'
                    or struct.unpack('>II', header[16:]) != (int(width), int(height))):
                raise ValueError('Snapshot PNG dimensions differ from manifest')
        elif not header.startswith(b'%!PS-Adobe'):
            raise ValueError('Invalid EPS snapshot')
    if seen != expected or {p.name for p in folder.iterdir()} != expected | {'snap_manifest.txt'}:
        raise ValueError('Missing or extra snapshot files')


def verify_help(text):
    lines = [line.strip() for line in text.splitlines()]
    if (f'Vehicle Sketch Pad {VERSION}' not in lines or f'OpenVSP 简体中文 {TAG}' not in lines
            or not any(line.startswith('用法：vsp ') for line in lines)):
        raise ValueError('Wrong packaged version or Chinese help')
    return {'help': [line for line in lines if line.startswith(
        ('Vehicle Sketch Pad ', 'OpenVSP 简体中文 ', '用法：vsp '))]}


def exercise(root, work, review, status):
    suffix = '.exe' if os.name == 'nt' else ''
    vsp, script = (root / (name + suffix) for name in ('vsp', 'vspscript'))
    wing = root / 'Official_Examples/vspaero_ex/Swept_Wing_API/TR1208.vsp3'
    shutil.copyfile(wing, work / wing.name)
    status['wing_input_sha256'] = digest(wing)
    checks = status['checks'] = {}

    def check(name, command, verify):
        # 保留实际失败，继续收集相互独立的检查。只上传固定输入的图、清单和结构化结果。
        result = checks[name] = {'passed': False}
        try:
            proc = subprocess.run(command, cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  timeout=120)
            result.update(exit_code=proc.returncode, output_sha256=hashlib.sha256(proc.stdout).hexdigest())
            if proc.returncode:
                raise RuntimeError('nonzero exit')
            result.update(verify(proc.stdout.decode('utf-8', errors='replace')) or {})
            result['passed'] = True
        except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as exc:
            result['error'] = str(exc) if isinstance(exc, (ValueError, RuntimeError)) else type(exc).__name__
            print(f'{name} failed: {result["error"]}', flush=True)

    def boundary(text):
        if smoke_markers(text, 'localization_boundary_smoke.as') != (True, False):
            raise ValueError('Model roundtrip failed')
        return verify_boundary_output(work)

    check('vsp-help', [vsp, '-help'], verify_help)
    check('vspscript-help', [script, '-help'], verify_help)
    check('roundtrip', [script, '-script', Path(__file__).resolve().with_name('localization_boundary_smoke.as')],
          boundary)

    def snap(name, model, option, number, stems):
        folder = review / name
        command = [vsp, model, option, number, '-snapdir', os.path.relpath(folder, work)]
        if sys.platform == 'linux':
            command = ['xvfb-run', '-a', '--server-args=-screen 0 1920x1200x24', *command]
        check(name, command, lambda _: snapshots(folder, stems))

    # 编号来自该版本 APIDefines.h。内置窗口导出会增加演示几何体，图片仍需人工审阅。
    snap('main', wing.name, '-snap', '67', {'Main'})
    snap('wing', wing.name, '-snapgeom', '2', WING)
    if checks['roundtrip']['passed']:
        model = Path('中文 100% & 文件/名称 & Wing 100%.vsp3')
        (work / model.parent).mkdir()
        shutil.copyfile(work / BOUNDARY_MODEL_FILENAME, work / model)
        status['names_input_sha256'] = digest(work / model)
        snap('tree', str(model), '-snap', '29', {'Geom_Browser'})
    else:
        checks['tree'] = {'passed': False, 'error': 'no_verified_input'}
    if not all(c['passed'] for c in checks.values()):
        raise RuntimeError('Incomplete native review; see status.json')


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
            exercise(root, work, review, status)
            status['phase'] = 'captured'
        else:
            raise ValueError('Use separate fetch and credential-free check steps')
    finally:
        status['outputs'] = {p.relative_to(review).as_posix(): digest(p) for p in sorted(review.glob('*/*'))
                             if p.is_file() and p.suffix in {'.txt', '.png', '.eps'}}
        path.write_text(json.dumps(status, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
