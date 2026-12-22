"""核对同一原生作业的最终 ZIP。窗口导出与人工目视分开留证。"""
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import struct
import subprocess
import sys
import zipfile

from backfill_verify import digest
from native_plan import asset_name, platforms_for, validate_inputs
from native_release import validate_report
from native_verify import BOUNDARY_MODEL_FILENAME, smoke_markers, verify_boundary_output

REPO = 'reliable-ly0411/OpenVSP-zh-CN'
# APIDefines.h 中的主窗口、几何树、机翼序号。3.57 新增结果选择窗口。
SCREENS = {'3.56.0': (67, 29, 2), '3.57.0': (68, 29, 2), '3.57.1': (68, 29, 2)}
WING = {'Wing_' + tab for tab in ('Gen', 'XForm', 'Mass', 'Sub', 'Plan', 'Sect',
                                  'Airfoil', 'Blending', 'Modify')}


def host_target(runner, version):
    if (version not in SCREENS or os.environ['GITHUB_REPOSITORY'] != REPO
            or os.environ['GITHUB_EVENT_NAME'] != 'workflow_dispatch'
            or os.environ['GITHUB_REF'] != 'refs/heads/main'
            or os.environ['RUNNER_ENVIRONMENT'] != 'github-hosted'):
        raise ValueError('Expected a manual hosted review on the localization main branch')
    target = next((t for t in platforms_for(version) if t['runner'] == runner), None)
    if not target:
        raise ValueError('Unexpected runner for this release family')
    system = {'ubuntu': 'Linux', 'windows': 'Windows', 'macos': 'Darwin'}[runner.split('-')[0]]
    machine = platform.machine().lower()
    arch = 'x86_64' if machine == 'amd64' else machine
    if (platform.system() != system or arch != target['arch']
            or os.environ['RUNNER_ARCH'] != ('X64' if arch == 'x86_64' else 'ARM64')):
        raise ValueError('Native system or CPU mismatch')
    return target


def extract_verified(package, work):
    root = work / package.stem
    with zipfile.ZipFile(package) as z:
        z.extractall(work)
        # zipfile 不还原执行位。仅还原原包已有的权限，不改原件或动态库。
        if os.name != 'nt':
            for info in z.infolist():
                mode = info.external_attr >> 16
                if not info.is_dir() and mode & 0o111:
                    (work / info.filename).chmod(mode & 0o777)
    return root.resolve()


def snapshots(folder, stems, min_width=1):
    expected = {stem + ext for stem in stems for ext in ('.png', '.eps')}
    seen = set()
    for line in (folder / 'snap_manifest.txt').read_text().splitlines():
        name, width, height = line.split('\t')
        if name not in expected or name in seen or int(width) < min_width or int(height) <= 0:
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


def verify_help(text, version, tag):
    lines = [line.strip() for line in text.splitlines()]
    if (f'Vehicle Sketch Pad {version}' not in lines or f'OpenVSP 简体中文 {tag}' not in lines
            or not any(line.startswith('用法：vsp ') for line in lines)):
        raise ValueError('Wrong packaged version or Chinese help')
    return {'help': [line for line in lines if line.startswith(
        ('Vehicle Sketch Pad ', 'OpenVSP 简体中文 ', '用法：vsp '))]}


def exercise(root, work, review, status, version, tag, *, verified_model=None):
    main_screen, tree_screen, wing_screen = SCREENS[version]
    suffix = '.exe' if os.name == 'nt' else ''
    vsp, script = (root / (name + suffix) for name in ('vsp', 'vspscript'))
    wing = root / 'Official_Examples/vspaero_ex/Swept_Wing_API/TR1208.vsp3'
    shutil.copyfile(wing, work / wing.name)
    status['wing_input_sha256'] = digest(wing)
    reference = os.environ.get('WING_REFERENCE_BUILD')
    if reference in ('success', 'failure'):
        status['upstream'] = dict(build=reference, source_sha=os.environ['WING_REFERENCE_SHA'])
        foil = wing.with_name('NACA63A012.af')
        shutil.copyfile(foil, work / foil.name)
        status['sidecar_sha256'] = digest(foil)
    checks = status['checks'] = {}

    def check(name, command, verify, results=checks):
        # 保留实际失败，继续收集相互独立的检查。只上传固定输入的图、清单和结构化结果。
        result = results[name] = {'passed': False}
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

    def help_lines(text):
        return verify_help(text, version, tag)

    # #60 的独立复核没有原始暂存模型，仍走原有双帮助及写入重读路径。
    if verified_model is None:
        check('vsp-help', [vsp, '-help'], help_lines)
    check('vspscript-help', [script, '-help'], help_lines)
    if verified_model is None:
        check('roundtrip', [script, '-script', Path(__file__).resolve().with_name('localization_boundary_smoke.as')],
              boundary)

    def snap(name, model, option, number, stems, min_width=1, *, program=vsp, results=checks):
        folder = review / name
        command = [program, model, option, str(number), '-snapdir', os.path.relpath(folder, work)]
        if sys.platform == 'linux':
            command = ['xvfb-run', '-a', '--server-args=-screen 0 1920x1200x24', *command]
        check(name, command, lambda _: snapshots(folder, stems, min_width), results)

    # 编号来自该版本 APIDefines.h。内置窗口导出会增加演示几何体，图片仍需人工审阅。
    snap('main', wing.name, '-snap', main_screen, {'Main'})
    snap('wing', wing.name, '-snapgeom', wing_screen, WING)
    if reference == 'success':
        # 两侧在同一工作目录使用同一份原包输入。原版仅供目视对照，单列退出状态。
        snap('upstream-wing', wing.name, '-snapgeom', wing_screen, WING,
             program=work.parent / 'original/build/vsp/vsp', results=status['upstream'])
    if verified_model is not None or checks['roundtrip']['passed']:
        model = Path('中文 100% & 文件/名称 & Wing 100%.vsp3')
        (work / model.parent).mkdir()
        shutil.copyfile(verified_model or work / BOUNDARY_MODEL_FILENAME, work / model)
        status['names_input_sha256'] = digest(work / model)
        # 新候选检查修复后的导出宽度。历史 #60 在修复前，须保留原尺寸。
        snap('tree', str(model), '-snap', tree_screen, {'Geom_Browser'},
             min_width=360 if verified_model is not None else 1)
    else:
        checks['tree'] = {'passed': False, 'error': 'no_verified_input'}
    if not all(c['passed'] for c in checks.values()):
        raise RuntimeError('Incomplete native review; see status.json')


def save_status(review, status):
    status['outputs'] = {p.relative_to(review).as_posix(): digest(p) for p in sorted(review.rglob('*'))
                         if p.is_file() and p != review / 'status.json'
                         and p.suffix in {'.txt', '.png', '.eps', '.json', '.vsp3'}}
    (review / 'status.json').write_text(json.dumps(status, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def check_screens(version, header):
    # 只接受已复核的顺序枚举。上游调整窗口时先重新确认实际序号。
    def index(enum, name):
        block = header.split('enum ' + enum + ' {', 1)[1].split('}', 1)[0]
        clean = re.sub(r'/\*.*?\*/|//[^\n]*', '', block, flags=re.S)
        if '=' in clean:
            raise ValueError('Unexpected explicit screen number')
        return [item.strip() for item in clean.split(',')].index(name)

    numbers = (index('GUI_VSP_SCREEN', 'VSP_MAIN_SCREEN'),
               index('GUI_VSP_SCREEN', 'VSP_MANAGE_GEOM_SCREEN'),
               index('GUI_GEOM_SCREEN', 'MS_WING_GEOM_SCREEN'))
    if numbers != SCREENS[version]:
        raise ValueError('Screen numbers differ from the reviewed release family')


def review_job(workspace):
    env = os.environ
    review, work = workspace / 'native-review', workspace / 'review-work'
    review.mkdir()
    status = dict(phase='identity', manual_visual_review='pending',
                  host=platform.platform(), machine=platform.machine())
    try:
        source, tag = env['SOURCE_SHA'], env['NEW_TAG']
        version = validate_inputs(source, tag)
        runner = env['REVIEW_RUNNER']
        platform_id = env['BACKFILL_PLATFORM']
        status.update(source_sha=source, tag=tag, workflow_sha=env['GITHUB_WORKFLOW_SHA'],
                      build_run_id=env['GITHUB_RUN_ID'], attempt=env['GITHUB_RUN_ATTEMPT'],
                      runner=runner, target=platform_id, artifact_id=env['PACKAGE_ID'],
                      artifact_digest=env['PACKAGE_DIGEST'].removeprefix('sha256:'))
        target = host_target(runner, version)
        expected = dict(GITHUB_SHA=source, GITHUB_WORKFLOW_SHA=source, GITHUB_JOB='build',
                        BACKFILL_SHA=source, BACKFILL_TAG=tag, BACKFILL_VERSION=version,
                        BACKFILL_PLATFORM=target['platform'], BACKFILL_ARCH=target['arch'],
                        BACKFILL_PYTHON=target['python'])
        if (any(env.get(k) != v for k, v in expected.items())
                or not re.fullmatch('[1-9][0-9]*', status['artifact_id'])
                or not re.fullmatch('[0-9a-f]{64}', status['artifact_digest'])):
            raise ValueError('Native build, matrix or package upload mismatch')

        # 外层工件身份来自同作业上传回执。最终 ZIP 另按上传前的报告逐项核对。
        status['phase'] = 'verify'
        output = workspace / 'deliverables'
        package = output / asset_name(version, platform_id)
        path = output / 'verification.json'
        status.update(archive=package.name, report_sha256=digest(path))
        if status['report_sha256'] != env['NATIVE_REPORT_SHA256']:
            raise ValueError('Native report changed after verification')
        report = json.loads(path.read_bytes())
        if (validate_report(report, package, source, tag, status['build_run_id'], source) != platform_id
                or not report['gui_review'].startswith('pending visual review')):
            raise ValueError('Expected same-job report pending visual review')
        status['sha256'] = report['sha256']
        inputs = workspace / 'gui-input'
        model = inputs / BOUNDARY_MODEL_FILENAME
        if report['filesystem_boundary'] != dict(verify_boundary_output(inputs), sha256=digest(model)):
            raise ValueError('Native boundary input mismatch')
        check_screens(version, (workspace / 'source/src/geom_api/APIDefines.h').read_text(encoding='utf-8'))
        work.mkdir()
        root = extract_verified(package, work)
        status['phase'] = 'exercise'
        try:
            if platform_id == 'win64':
                # 仅在新原生作业使用同机对照。旧运行及其他平台继续保留原有判定。
                from pair.windows import review as compare_windows
                status['verified_model_sha256'] = report['filesystem_boundary']['sha256']
                compare_windows(root, work, review, status, version, tag, model)
            else:
                exercise(root, work, review, status, version, tag, verified_model=model)
        finally:
            status['zip_unchanged'] = digest(package) == report['sha256']
        if not status['zip_unchanged']:
            raise ValueError('Native ZIP changed during review')
        status['phase'] = 'compared' if platform_id == 'win64' else 'captured'
    except Exception as exc:
        status['error'] = type(exc).__name__
        raise
    finally:
        save_status(review, status)


if __name__ == '__main__':
    review_job(Path(os.environ['GITHUB_WORKSPACE']))
