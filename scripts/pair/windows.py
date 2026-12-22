"""Windows 原生作业的同机对照。比较实际输出，窗口内容仍须人工审阅。"""
from hashlib import sha256
from pathlib import Path
import re
import zipfile

from pair import pair
from pair.pair import gui, require
from native_verify import BOUNDARY_MODEL_NAMES

# 官网旧版目录的 Windows x64 / Python 3.11 完整下载件。键为上游版本，值为字节数、实测 SHA-256。
# 只固定原件身份，不登记某个版本预期失败或通过。
OFFICIAL = {
    '3.56.0': (79691087, '1dded266f562209f0885381d17989171c4007e38a57ce104573bbaa8b51a5af4'),
    '3.57.0': (130955832, '59473f71b500e72a5fc8d7e31c1013ecb9b17c8eba356c71752b2003a7ebc103'),
    '3.57.1': (131013773, 'd8ad0e75d0ab5132ae4b2a81dedcb6e28704280f15809b6396f02de8ae54eefe'),
}


def official_source(version):
    require(version in OFFICIAL, 'Unverified official Windows source for ' + version)
    size, digest = OFFICIAL[version]
    name = f'OpenVSP-{version}-win64-Python3.11.zip'
    return dict(name=name, url='https://openvsp.org/zips/old/windows/' + name,
                size=size, sha256=digest, root=f'OpenVSP-{version}-win64')


def extract_official(version, archive, dest):
    pin = official_source(version)
    require(archive.stat().st_size == pin['size'] and gui.digest(archive) == pin['sha256'],
            'Official Windows ZIP mismatch')
    root = pin['root']
    with zipfile.ZipFile(archive) as z:
        require(all(n.startswith(root + '/') for n in z.namelist())
                and z.read(root + '/CHANGELOG.md').startswith(f'# [OpenVSP {version}]'.encode()),
                'Unexpected official version or layout')
    gui.extract_verified(archive, dest)
    return (dest / root).resolve()


def failure_kind(record, folder):
    # 只识别两侧本次实测且无残图的明确表现。输出缺失、额外报错或未知退出一律不推断。
    images = folder.with_name(folder.name + '-images')
    if record['state'] != 'exited' or (images.exists() and any(images.iterdir())):
        return None
    streams = [(folder / name).read_bytes() for name in ('stdout.txt', 'stderr.txt')]
    if any(sha256(raw).hexdigest() != record['files'][name]
           for raw, name in zip(streams, ('stdout.txt', 'stderr.txt'))):
        return None
    out, err = [raw.splitlines() for raw in streams]
    if (record['exit_code'] == 3221226525 and record['model'] == pair.MODEL
            and not err and len(out) == 1
            and re.fullmatch(rb'Discarding [0-9]+ unused default FEA properties\.', out[0])):
        return 'no_export_after_default_fea_message'
    if record['exit_code'] != 2 or record['command'][2] != '-snap':
        return None
    # 区分文件错误和提示语言。两侧另比完整 stderr，不要求解析器固定重试次数。
    path = record['model'].encode('ascii', 'replace')
    warning = b'I/O warning : failed to load "' + path + b'": No such file or directory'
    xml = b'could not parse XML document'
    if (b'?' not in path or warning not in err or xml not in err
            or any(line != warning and not line.startswith(xml) for line in err)):
        return None
    if out == [b'Could not read ' + path]:
        record['read_prompt'] = 'en'
    elif out == ['无法读取 '.encode() + path]:
        record['read_prompt'] = 'zh'
    else:
        return None
    return 'unreadable_question_mark_path'


def compare_case(original, localized):
    # 这里只判同一作业内、同一项指令的差异。没有把进程错误改写成导出成功。
    if any(row['state'] not in ('observed', 'exited', 'incomplete') for row in (original, localized)):
        return 'unobserved'
    if any(original.get(k) != localized.get(k) for k in
           ('command', 'model', 'model_sha256', 'sidecar_sha256')):
        return 'mismatch'
    if (not original.get('model_sha256') or not original.get('command') or not original.get('model')
            or (original['model'] == pair.MODEL and not original.get('sidecar_sha256'))):
        return 'unobserved'

    def exported(item):
        return (item['state'] == 'observed' and item['exit_code'] == 0
                and item.get('image_inventory') == 'complete')

    if exported(original):
        if exported(localized):
            return 'both_exported'
        return 'regression' if localized['state'] in ('exited', 'incomplete') else 'unobserved'
    kind = original.get('failure_kind')
    if (original['state'] != 'exited'
            or kind not in ('no_export_after_default_fea_message', 'unreadable_question_mark_path')):
        return 'unconfirmed'
    if kind == 'unreadable_question_mark_path' and original.get('read_prompt') != 'en':
        return 'unconfirmed'
    if exported(localized):
        return 'localized_improved'
    if (localized['state'] != 'exited' or kind != localized.get('failure_kind')
            or original['exit_code'] != localized['exit_code']):
        return 'unconfirmed'
    if kind == 'no_export_after_default_fea_message':
        return 'shared_failure' if original['files'] == localized['files'] else 'unconfirmed'
    if original['files']['stderr.txt'] != localized['files']['stderr.txt']:
        return 'unconfirmed'
    # 同类读取失败不能掩盖中文版提示退回英文。
    if localized.get('read_prompt') == 'en':
        return 'regression'
    return 'shared_failure' if localized.get('read_prompt') == 'zh' else 'unconfirmed'


# 零退出和齐全的文件可能伴随读取错误。只认明确诊断，不要求两种语言的正常进度文字一致。
DIAGNOSTIC = re.compile(
    r"\b(?:errors?|warnings?|failed|failure|could not|couldn't|cannot|can't|unable to|no such file|not found|invalid|exception)\b"
    r"|无法|失败|出错|错误|未能|警告|不存在|找不到|不能读取", re.IGNORECASE)


def check_output(folder, record):
    for name in ('stdout.txt', 'stderr.txt'):
        lines = (folder / name).read_text(encoding='utf-8').splitlines()
        for n, line in enumerate(lines, 1):
            # 零计数只是摘要。同一行后面若另有报错，仍须保留并拒绝。
            detail = re.sub(r'\b0\s+(?:errors?|warnings?)\b|无(?:错误|警告)', '', line, flags=re.I)
            if DIAGNOSTIC.search(detail):
                record['diagnostic'] = dict(stream=name, line=n)
                raise ValueError('Unexpected application diagnostic in ' + name)


def read_names(output, record):
    # 只读取完整的名称标记，保留空格、实体文本和重复项。输出不完整时不作优劣推断。
    lines = [s.strip() for s in output.read_bytes().splitlines() if s.strip().startswith(b'@@')]
    require(len(lines) == len(BOUNDARY_MODEL_NAMES) + 1 and lines[-1] == b'@@DONE'
            and all(s.startswith(b'@@NAME|') and s.endswith(b'|END') for s in lines[:-1]),
            'Incomplete name readback')
    record['names'] = [s[7:-4].decode('utf-8') for s in lines[:-1]]
    record['names_match'] = sorted(record['names']) == sorted(BOUNDARY_MODEL_NAMES)
    record['name_order_changed'] = record['names_match'] and tuple(record['names']) != BOUNDARY_MODEL_NAMES
    check_output(output.parent, record)


def review(root, work, evidence, status, version, tag, model):
    # 复用刚才由同一构建的原生验证写入并重读的 14 名称文件。不能用机翼或旧工件顶替。
    status.update(comparison='unconfirmed', name_display='not_observed')
    directory = evidence / 'windows'
    directory.mkdir()
    sample = directory / 'names.vsp3'
    # 原生入口已核对 XML 和名称（含重复次数）。两条路径使用同一份已核字节。
    raw = model.read_bytes()
    status['names_input_sha256'] = sha256(raw).hexdigest()
    require(status['names_input_sha256'] == status['verified_model_sha256'], 'Boundary model changed')
    sample.write_bytes(raw)
    examples = root / 'Official_Examples/vspaero_ex/Swept_Wing_API'
    fixtures = {pair.NAMES: raw, 'names.vsp3': raw,
                'read_names.as': Path(__file__).with_name('read_names.as').read_bytes(),
                pair.MODEL: (examples / pair.MODEL).read_bytes(),
                pair.FOIL: (examples / pair.FOIL).read_bytes()}
    status['wing_input_sha256'] = sha256(fixtures[pair.MODEL]).hexdigest()
    status['sidecar_sha256'] = sha256(fixtures[pair.FOIL]).hexdigest()
    status['official'] = official_source(version)
    archive = pair.download_official(status['official'], work)
    original = extract_official(version, archive, work / 'official')
    main, tree, wing = gui.SCREENS[version]
    cases = [('main', pair.MODEL, '-snap', main, {'Main'}),
             ('wing', pair.MODEL, '-snapgeom', wing, gui.WING),
             ('tree', pair.NAMES, '-snap', tree, {'Geom_Browser'})]
    sides = status['sides'] = {
        side: {label: dict(state='not_observed', exit_code=None)
               for label in ('vspscript-help', 'read-names', 'main', 'wing', 'tree')}
        for side in ('official', 'localized')}
    status['checks'] = sides['localized']
    status['verdicts'] = dict.fromkeys(('main', 'wing', 'tree', 'read-names'), 'unobserved')
    active = work / 'case'
    for side, app in [('official', original), ('localized', root)]:
        dest = directory / side
        dest.mkdir()
        active.mkdir()
        for name, raw in fixtures.items():
            (active / name).parent.mkdir(exist_ok=True)
            (active / name).write_bytes(raw)
        items = sides[side]
        helper = items['vspscript-help']
        log = dest / 'vspscript-help'

        def check_version():
            check_output(log, helper)
            text = '\n'.join((log / name).read_text(encoding='utf-8', errors='replace')
                             for name in ('stdout.txt', 'stderr.txt'))
            if side == 'localized':
                helper.update(gui.verify_help(text, version, tag))
            else:
                require(f'Vehicle Sketch Pad {version}' in (line.strip() for line in text.splitlines()),
                        'Official version mismatch')

        pair.case(app / 'vspscript.exe', ['-help'], active, log, helper, check_version)
        helper['passed'] = helper['state'] == 'observed'
        require(helper['passed'], 'Missing or invalid Windows help on ' + side)
        pair.check_inputs(active, fixtures)
        reader = items['read-names']
        reader['model_sha256'] = status['names_input_sha256']
        pair.case(app / 'vspscript.exe', ['-script', 'read_names.as'], active, dest / 'read-names', reader,
                  lambda: read_names(dest / 'read-names/stdout.txt', reader))
        reader['passed'] = reader['state'] == 'observed' and reader.get('names_match', False)
        pair.check_inputs(active, fixtures)
        for label, path, option, number, stems in cases:
            item = items[label]
            digest = status['wing_input_sha256'] if path == pair.MODEL else status['names_input_sha256']
            item.update(model=str(path), model_sha256=digest,
                        sidecar_sha256=status['sidecar_sha256'] if path == pair.MODEL else None)
            # 两侧给应用的输出路径也完全一致，命令结束后再单独保存原图和残图。
            images = active / label
            images.mkdir()

            def check_export():
                pair.check_images(images, stems, item, side == 'localized' and label == 'tree')
                check_output(dest / label, item)

            try:
                args = [str(path), option, str(number), '-snapdir', label]
                pair.case(app / 'vsp.exe', args, active, dest / label, item, check_export)
            finally:
                images.rename(dest / (label + '-images'))
            item['passed'] = item['state'] == 'observed'
            item['failure_kind'] = failure_kind(item, dest / label)
            pair.check_inputs(active, fixtures)
        active.rename(work / ('completed-' + side))

    require(gui.digest(archive) == status['official']['sha256'], 'Official ZIP changed')
    require(gui.digest(sample) == gui.digest(model) == status['verified_model_sha256'], 'Model changed')
    status['verdicts'] = {label: compare_case(sides['official'][label], sides['localized'][label])
                          for label, *_ in cases}
    original_names, local_names = (sides[k]['read-names'] for k in ('official', 'localized'))
    names_result = 'unobserved'
    if original_names['state'] == local_names['state'] == 'observed':
        if local_names['names_match']:
            names_result = 'both_preserved' if original_names['names_match'] else 'localized_improved'
        else:
            names_result = 'regression' if original_names['names_match'] else 'unconfirmed'
    status['verdicts']['read-names'] = names_result
    status['name_display'] = 'pending_visual' if sides['localized']['tree']['passed'] else 'not_observed'
    accepted = {'both_exported', 'localized_improved', 'shared_failure', 'both_preserved'}
    require(all(v in accepted for v in status['verdicts'].values()), 'Unresolved Windows comparison')
    status['comparison'] = 'compared_pending_visual'
