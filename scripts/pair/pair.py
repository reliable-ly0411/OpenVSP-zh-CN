"""同机补证。只接收固定原件，不能改变原构建结论，无发布或重试入口。"""
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
from urllib.request import urlopen
import zipfile
import xml.etree.ElementTree as ET

# 从本次主线检出加载既有只读核验函数。
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import native_gui as gui
from native_verify import BOUNDARY_MODEL_NAMES
from native_plan import asset_name
from native_promote import artifact_record, download_artifact, extract_artifact, latest_jobs, paginated
from native_release import GitHub, validate_report

HERE = Path(__file__).resolve().parent
PINS = json.loads((HERE / 'pins.json').read_bytes())
# 同版本换批时一起复核运行、步骤名和各平台原件。保留历史观察目录名，例如 zh61。
BUILD = PINS.pop('build')
RUN, SHA, TAG = BUILD['run_id'], BUILD['source_sha'], BUILD['tag']
VERSION = TAG.split('-zh-CN.rc.')[0]
LOCALIZED = f"zh{BUILD['run_number']}"
SIDES = ('official', LOCALIZED)
SCRIPT = 'ed987e52b1b3444775b1ba81afa4eab5146457005adfe1e50254f80643c5f8a2'
MODEL, FOIL = 'TR1208.vsp3', 'NACA63A012.af'
BOUNDARY_SCRIPT = 'localization_boundary_smoke.as'
BOUNDARY_HASH = '3fc07b7491cf3a2216a2bc8226469ecd253967c8942a8a61ebf0560d25c5fa2f'
NAMES = Path('中文 100% & 文件/名称 & Wing 100%.vsp3')
SPECIAL = Path('中文 100% & 文件/机翼 & TR1208 100%.vsp3')


def require(ok, why):
    if not ok:
        raise ValueError(why)


def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def origin(key, run, jobs, artifacts):
    # 仅受审清单指定的原包可用于补证。不得复用或改写晋级的成功条件。
    pin = PINS[key]
    expected = dict(id=RUN, run_number=BUILD['run_number'], run_attempt=1, workflow_id=389383519,
                    path='.github/workflows/native-prerelease.yml', event='workflow_dispatch',
                    head_branch='main', head_sha=SHA, status='completed', conclusion=BUILD['conclusion'])
    require(run['repository']['full_name'] == gui.REPO and
            all(run.get(k) == v for k, v in expected.items()), 'wrong original run')
    index = {x['name']:x for x in latest_jobs(jobs, RUN, SHA, 1)}
    require(all(index[name]['conclusion'] == 'success' for name in ('plan', 'regression')), 'plan or tests')
    job = index[VERSION + ' / ' + key]
    names = BUILD['steps']
    steps = {s['name']: s['conclusion'] for s in job['steps']}
    require(job['id'] == pin['job'] and job['status'] == 'completed' and job['conclusion'] == pin['prior']
            and job['labels'] == [pin['runner']] and steps.get(names['package']) == 'success'
            and steps.get(names['review']) == pin['prior']
            and steps.get(names['evidence']) == 'success', 'wrong original job')
    a = artifact_record(artifacts, 'native-package-' + key)
    owner = a['workflow_run']
    require(a['id'] == pin['artifact_id'] and a['digest'] == pin['digest'] and a['size_in_bytes'] == pin['size']
            and owner['id'] == RUN and owner['head_sha'] == SHA and owner['head_branch'] == 'main'
            and owner['repository_id'] == owner['head_repository_id'] == 1329555580, 'wrong original upload')
    return a


def fetch(key, inbox):
    client = GitHub(gui.REPO)
    path = f'actions/runs/{RUN}'
    a = origin(key, client.api(path), paginated(client.api, path + '/jobs?filter=all', 'jobs'),
               paginated(client.api, path + '/artifacts', 'artifacts'))
    inbox.mkdir()
    download_artifact(client, a, inbox / 'package.zip')


def official_file(key, inbox):
    return download_official(PINS[key]['official'], inbox)


def download_official(op, inbox):
    # 仅取已审的固定公开直链。摘要为整包独立读数，非发行方签名。
    out = inbox / op['name']
    with urlopen(op['url'], timeout=120) as resp, out.open('xb') as f:
        require(resp.geturl() == op['url'] and resp.status == 200, 'unexpected response')
        shutil.copyfileobj(resp, f)
    # 两路调用方均在解压前核对大小和完整摘要，运行后另行回读。
    return out


def prepare(key, outer, official, base):
    pin = PINS[key]
    op = pin['official']
    require(outer.stat().st_size == pin['size'] and 'sha256:' + gui.digest(outer) == pin['digest'], 'transport mismatch')
    require(official.stat().st_size == op['size'] and gui.digest(official) == op['sha256'], 'official ZIP mismatch')
    if key == 'win64':
        require(gui.digest(HERE / 'wing.as') == SCRIPT, 'unreviewed case')
    name = asset_name(VERSION, key)
    members = {name, 'verification.json'}
    if key != 'win64':
        members.add('toolchain.json')
    base.mkdir()
    bundle = base / 'bundle'
    extract_artifact(outer, bundle, members)
    path = bundle / 'verification.json'
    rep = json.loads(path.read_bytes())
    package = bundle / name
    require(gui.digest(path) == pin['report'] and rep['sha256'] == pin['package']
            and rep['filesystem_boundary']['sha256'] == pin['historical_model_sha256']
            and rep['gui_review'].startswith('pending visual review')
            and validate_report(rep, package, SHA, TAG, RUN, SHA) == key, 'report mismatch')
    with zipfile.ZipFile(official) as archive:
        require(archive.testzip() is None and all(n.startswith(op['root'] + '/') for n in archive.namelist()),
                'official directory mismatch')
    # 仅还原 ZIP 自带的可执行位。两程序均保持各自原包的目录和资源。
    gui.extract_verified(official, base / 'official')
    roots = {'official':(base / 'official' / op['root']).resolve(),
             LOCALIZED: gui.extract_verified(package, base / LOCALIZED)}
    for folder in roots.values():
        for exe in ('vsp', 'vspscript'):
            require((folder / (exe + ('.exe' if key == 'win64' else ''))).is_file(), 'entry point missing')
    inputs = {}
    for name in (MODEL, FOIL):
        raw = (roots[LOCALIZED] / 'Official_Examples/vspaero_ex/Swept_Wing_API' / name).read_bytes()
        require(sha256(raw).hexdigest() == pin['common'][name], 'common input mismatch')
        inputs[name] = raw
    return roots, inputs


def wing_markers(stdout, saved):
    want = ['@@VERSION|OpenVSP ' + VERSION]
    for stage in ('open', 'reopen', 'special'):
        want += ['@@COUNT|' + stage + '|1', '@@NAME|' + stage + '|WingGeom|END']
    want += ['@@DONE']
    lines = [line.strip() for line in stdout.decode('utf-8', errors='replace').splitlines()]
    require([line for line in lines if line.startswith('@@')] == want, 'missing or different observations')
    require(saved.is_file() and saved.stat().st_size>0, 'missing saved file')


def application_env(cwd):
    # 每侧重建同路径的空用户目录。保留系统启动与语言所需变量，不带 CI 指令和凭据。
    keys = {'PATH', 'SYSTEMROOT', 'WINDIR', 'COMSPEC', 'PATHEXT', 'TEMP', 'TMP', 'TMPDIR',
            'LANG', 'LANGUAGE', 'LC_ALL', 'LC_CTYPE', 'USER', 'USERNAME', 'LOGNAME',
            'PROGRAMFILES', 'PROGRAMFILES(X86)', 'PROGRAMDATA', 'COMMONPROGRAMFILES', 'SYSTEMDRIVE'}
    env = {k: v for k, v in os.environ.items() if k.upper() in keys}
    home = (cwd / 'home').resolve()
    home.mkdir(exist_ok=True)
    env.update(HOME=str(home), USERPROFILE=str(home))
    if os.name == 'nt':
        for key in ('APPDATA', 'LOCALAPPDATA'):
            (home / key).mkdir(exist_ok=True)
            env[key] = str(home / key)
    return env


def case(program, args, cwd, out, result, validate):
    # 每个正常入口一次。日志只留在独立观察目录，不转发环境，不将异常当作程序退出。
    result.update(command=[program.name, *args], exit_code=None, state='not_started')
    out.mkdir()
    try:
        with (out / 'stdout.txt').open('xb') as stdout, (out / 'stderr.txt').open('xb') as stderr:
            process = subprocess.run([program, *args], cwd=cwd, env=application_env(cwd),
                                     stdout=stdout, stderr=stderr, timeout=120)
        result.update(exit_code=process.returncode, state='exited')
        if process.returncode == 0:
            try:
                validate()
                result['state'] = 'observed'
            except (ValueError, OSError) as exc:
                result['state'] = 'incomplete'
                result['reason'] = str(exc) if isinstance(exc, ValueError) else type(exc).__name__
    except (subprocess.TimeoutExpired, OSError) as exc:
        result['state'] = type(exc).__name__
        raise
    finally:
        result['files'] = {p.name:gui.digest(p) for p in out.iterdir() if p.is_file()}
        save(out / 'record.json', result)


def check_inputs(active, fixtures):
    for path, raw in fixtures.items():
        require((active / path).read_bytes() == raw, 'changed paired input')


def check_images(folder, stems, result, localized_tree):
    # 两版同查完整性。只有汉化树受 360 的修复指标约束，不把原版布局差异算成原版故障。
    gui.snapshots(folder, stems)
    result['image_inventory'] = 'complete'
    rows = (folder / 'snap_manifest.txt').read_text().splitlines()
    result['export_sizes'] = {name: [int(w), int(h)] for name, w, h in (r.split('\t') for r in rows)}
    if localized_tree:
        result['localized_min_width'] = 360
        require(all(w >= 360 for w, h in result['export_sizes'].values()),
                'localized tree narrower than 360')


def make_names(program, base, evidence, result):
    # 在本次同机环境仅由官方程序生成一份公开样本，原字节供两侧读取。
    work = base / 'seed'
    work.mkdir()
    source = Path(gui.__file__).with_name(BOUNDARY_SCRIPT)
    raw = source.read_bytes().replace(b'\r\n', b'\n')
    require(sha256(raw).hexdigest() == BOUNDARY_HASH, 'different boundary script')
    (work / BOUNDARY_SCRIPT).write_bytes(raw)
    out = evidence / 'seed'
    result.update(source='new_official_generation', script_sha256=BOUNDARY_HASH)
    generated = work / gui.BOUNDARY_MODEL_FILENAME

    def validate():
        message = b'\n'.join((out / n).read_bytes() for n in ('stdout.txt', 'stderr.txt'))
        require(gui.smoke_markers(message.decode('utf-8', errors='replace'), BOUNDARY_SCRIPT) == (True, False),
                'missing or failed generation marker')
        result.update(gui.verify_boundary_output(work))
        names = [node.text for node in ET.parse(generated).findall('Vehicle/Geom/ParmContainer/Name')]
        require(tuple(names) == BOUNDARY_MODEL_NAMES, 'unexpected name order')

    try:
        case(program, ['-script', BOUNDARY_SCRIPT], work, out, result, validate)
    finally:
        if generated.is_file() and not generated.is_symlink():
            shutil.copyfile(generated, out / 'new-names.vsp3')
            result['generated_model_sha256'] = gui.digest(out / 'new-names.vsp3')
    if result['state'] == 'observed':
        return (out / 'new-names.vsp3').read_bytes()
    return None


def collect(key, roots, inputs, base, evidence, status=None):
    if status is None:
        status = {}
    active = base / 'case'
    fixtures = dict(inputs)
    main, tree, wing = gui.SCREENS[VERSION]
    cases = [('main', MODEL, '-snap', main, {'Main'}),
             ('wing', MODEL, '-snapgeom', wing, gui.WING)]
    win = key == 'win64'
    if win:
        fixtures.update({SPECIAL: inputs[MODEL], SPECIAL.parent / FOIL: inputs[FOIL],
                         'wing.as': (HERE / 'wing.as').read_bytes()})
        cases.extend([('tree', MODEL, '-snap', tree, {'Geom_Browser'}),
                      ('tree-special', SPECIAL, '-snap', tree, {'Geom_Browser'}),
                      ('tree-names', NAMES, '-snap', tree, {'Geom_Browser'})])

    # 未执行的另一侧和后续项也显式记录。观测缺失时不声称两侧相同。
    labels = (['files'] if win else []) + [item[0] for item in cases]
    sides = status['sides'] = {
        side: {label: dict(state='not_observed', exit_code=None) for label in labels}
        for side in SIDES}
    if win:
        status['seed'] = {}
        names = make_names(roots['official'] / 'vspscript.exe', base, evidence, status['seed'])
        if names is not None:
            fixtures[NAMES] = names

    incomplete = []
    for side in SIDES:
        folder = roots[side]
        dest = evidence / side
        dest.mkdir()
        active.mkdir()
        for path, raw in fixtures.items():
            (active / path).parent.mkdir(exist_ok=True)
            (active / path).write_bytes(raw)
        observed = sides[side]
        try:
            if win:
                out = dest / 'files'
                check_inputs(active, fixtures)
                observed['files'].update(model_sha256=sha256(inputs[MODEL]).hexdigest(),
                                         sidecar_sha256=sha256(inputs[FOIL]).hexdigest())
                case(folder / 'vspscript.exe', ['-script', 'wing.as'], active, out, observed['files'],
                     lambda: wing_markers((out / 'stdout.txt').read_bytes(), active / 'copy.vsp3'))
            exe = folder / ('vsp.exe' if win else 'vsp')
            for label, path, flag, number, stems in cases:
                item = observed[label]
                if path not in fixtures:
                    item['reason'] = 'no_verified_seed'
                    continue
                check_inputs(active, fixtures)
                item.update(model=str(path), model_sha256=sha256(fixtures[path]).hexdigest(),
                            model_source='new_official_generation' if path == NAMES else LOCALIZED + '_example',
                            sidecar_sha256=None if path == NAMES else sha256(inputs[FOIL]).hexdigest())
                (active / label).mkdir()
                localized_tree = side == LOCALIZED and number == tree
                case(exe, [str(path), flag, str(number), '-snapdir', label], active, dest / label,
                     item, lambda: check_images(active / label, stems, item, localized_tree))
            check_inputs(active, fixtures)
        finally:
            save(dest / 'observations.json', observed)
            for name in [c[0] for c in cases] + ['copy.vsp3']:
                p = active / name
                if p.exists():
                    p.rename(dest / (name if name == 'copy.vsp3' else name + '-images'))
            active.rename(base / ('input-' + side))
        if any(item['state'] != 'observed' for item in observed.values()):
            incomplete.append(side)
    require(not incomplete, 'nonzero or incomplete: ' + ','.join(incomplete))


def main():
    phase, key = sys.argv[1:]
    pin = PINS[key]
    require(gui.host_target(pin['runner'], VERSION)['platform'] == key, 'unapproved native job')
    require(os.environ['GITHUB_WORKFLOW_SHA'] == os.environ['GITHUB_SHA'] and
            os.environ['GITHUB_JOB'] == 'pair' and os.environ['GITHUB_RUN_ATTEMPT'] == '1' and
            os.environ['GITHUB_WORKFLOW_REF'] == f'{gui.REPO}/.github/workflows/native-pair.yml@refs/heads/main',
            'review workflow mismatch')
    inbox = Path('incoming')
    if phase == 'fetch':
        fetch(key, inbox)
        return
    require(phase == 'observe' and 'GH_TOKEN' not in os.environ and 'GITHUB_TOKEN' not in os.environ,
            'expected separate credential-free observation')
    base = Path('paired')
    evidence = Path('observations')
    evidence.mkdir()
    status = dict(original_run=RUN, source_sha=SHA, tag=TAG, platform=key, original_conclusion=BUILD['conclusion'],
                pin=pin, script_sha256=SCRIPT if key == 'win64' else None, review_sha=os.environ['GITHUB_SHA'],
                review_run=os.environ['GITHUB_RUN_ID'], attempt=os.environ['GITHUB_RUN_ATTEMPT'],
                system=platform.platform(), machine=platform.machine(), manual_visual_review='pending',
                runtime='original ZIP, no extra libraries', desktop='not_observed',
                display_conditions=dict(resolution=None, work_area=None, scale=None, visible_window=None),
                runner_image={k: os.environ.get(k) for k in ('ImageOS', 'ImageVersion', 'RUNNER_ARCH')}, phase='inputs',
                workdir='paired/case', isolated_home=True, order=list(SIDES),
                special_path=SPECIAL.as_posix() if key == 'win64' else None)
    try:
        official = official_file(key, inbox)
        outer = inbox / 'package.zip'
        roots, inputs = prepare(key, outer, official, base)
        status['phase'] = 'observations'
        try:
            collect(key, roots, inputs, base, evidence, status)
        finally:
            status['inputs_unchanged'] = (gui.digest(official) == pin['official']['sha256'] and
                'sha256:' + gui.digest(outer) == pin['digest'] and gui.digest(base / 'bundle' / asset_name(VERSION, key)) == pin['package'])
        require(status['inputs_unchanged'], 'changed ZIP')
        status['phase'] = 'observed_pending_review'
    except Exception as exc:
        status['error'] = type(exc).__name__
        raise
    finally:
        status['outputs'] = {p.relative_to(evidence).as_posix():gui.digest(p) for p in evidence.rglob('*') if p.is_file()}
        save(evidence / 'status.json', status)


if __name__ == '__main__':
    main()
