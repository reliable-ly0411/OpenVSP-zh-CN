#!/usr/bin/env python3
"""Add-only draft recovery and read-back verification for a NEW native prerelease.

Never move tags, delete assets, overwrite assets, or edit a published Release.
A failed upload leaves a resumable unpublished draft; rerun with the same bytes.
"""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from urllib.parse import quote
import zipfile

from backfill_verify import digest
from native_abi import NUMPY_VERSION, REQUIREMENTS, check_numpy_pin
from native_functional import validate_functional_summary
from check_localization_release import AIRSHOW_VERSIONS, check_archive_models
from native_plan import (REQUIRED_CHECKS, asset_name, next_public_tag, platforms_for,
                         previous_delivery, validate_identity, validate_inputs)
from upstream_release_notes import upstream_release_notes


def validate_report(report, package, source_sha, tag, run_id, workflow_sha):
    # 已归档的原包按原始身份核对。新构建、归集和晋级入口另核下一公开号。
    version = validate_identity(source_sha, tag)
    native_platform = report.get('platform')
    target = next((p for p in platforms_for(version) if p['platform'] == native_platform), None)
    if target is None:
        raise ValueError('Unknown native platform report')
    exact = dict(schema=2, tag=tag, source_sha=source_sha, version=version,
                 platform=native_platform, architecture=target['arch'], python=target['python'],
                 workflow_sha=workflow_sha, run_id=str(run_id), archive=asset_name(version, native_platform))
    if any(report.get(k) != value for k, value in exact.items()):
        raise ValueError('Verification report source/platform/run does not match')
    if report.get('source_tracked_files_clean') is not True:
        raise ValueError('Clean tracked source files were not verified')
    checks = report.get('checks', [])
    if not isinstance(checks, list) or len(checks) != len(REQUIRED_CHECKS) or set(checks) != REQUIRED_CHECKS:
        raise ValueError('Required native checks are missing or unknown')
    validate_functional_summary(report.get('functional_smoke'))
    if version in AIRSHOW_VERSIONS:
        if report.get('build_numpy') != NUMPY_VERSION:
            raise ValueError('CMake build NumPy ABI was not verified')
        if report.get('source_worktree_clean') is not True:
            raise ValueError('Clean source worktree was not verified')
    if report.get('requirements_install', {}).get('numpy') != NUMPY_VERSION:
        raise ValueError('Fresh runtime NumPy ABI was not verified')
    if not package.is_file() or package.stat().st_size != report.get('bytes') or digest(package) != report.get('sha256'):
        raise ValueError('Package bytes differ from native verification report')
    with zipfile.ZipFile(package) as archive:
        if archive.testzip():
            raise ValueError('Package ZIP integrity failed')
        if version in AIRSHOW_VERSIONS:
            if package.name != exact['archive'] or any(not name.startswith(package.stem + '/')
                                                       for name in archive.namelist()):
                raise ValueError('Release ZIP name and extracted root must match the version and platform')
            check_archive_models(archive)
            for name in REQUIREMENTS:
                member = f'{package.stem}/python/{name}'
                if archive.namelist().count(member) != 1:
                    raise ValueError(f'Expected exactly one {member}')
                check_numpy_pin(archive.read(member), name)
    return native_platform


def prepare_assets(artifacts, output, source_sha, tag, run_id, workflow_sha):
    version = validate_inputs(source_sha, tag)
    reports = list(artifacts.rglob('verification.json'))
    if len(reports) != len(platforms_for(version)):
        raise ValueError('All five native verification reports are required')
    selected = {}
    for path in reports:
        report = json.loads(path.read_text(encoding='utf-8'))
        # Derive the filename from the validated platform, never a path in JSON.
        package = path.parent / asset_name(version, report.get('platform'))
        native_platform = validate_report(report, package, source_sha, tag, run_id, workflow_sha)
        if native_platform in selected:
            raise ValueError('Duplicate native platform report')
        selected[native_platform] = package
    if {p.resolve() for p in artifacts.rglob('*.zip')} != {p.resolve() for p in selected.values()}:
        raise ValueError('Unexpected or missing ZIP artifact')
    if output.exists() and any(output.iterdir()):
        raise ValueError('Refusing to replace a populated release staging directory')
    output.mkdir(parents=True, exist_ok=True)
    for package in selected.values():
        shutil.copyfile(package, output / package.name)
    manifest = ''.join(f'{digest(path)}  {path.name}\n' for path in sorted(output.glob('*.zip')))
    (output / 'SHA256SUMS.txt').write_bytes(manifest.encode('utf-8'))
    verify_manifest(output, version)
    return selected


def verify_manifest(directory, version):
    expected = {asset_name(version, p['platform']) for p in platforms_for(version)}
    if {p.name for p in directory.iterdir()} != expected | {'SHA256SUMS.txt'}:
        raise ValueError('Public assets must be exactly five ZIPs and SHA256SUMS.txt')
    sums = {}
    manifest = (directory / 'SHA256SUMS.txt').read_bytes()
    for line in manifest.decode('utf-8').splitlines():
        match = re.fullmatch(r'([0-9a-f]{64})  ([^/\\]+\.zip)', line)
        if not match or match[2] in sums:
            raise ValueError('Noncanonical or duplicate checksum entry')
        sums[match[2]] = match[1]
    if set(sums) != expected:
        raise ValueError('Checksum manifest must cover every published ZIP exactly once')
    canonical = ''.join(f'{sums[name]}  {name}\n' for name in sorted(expected))
    if manifest != canonical.encode('utf-8'):
        raise ValueError('Checksum manifest must use sorted filenames and LF endings')
    for name, checksum in sums.items():
        if digest(directory / name) != checksum:
            raise ValueError('Package checksum mismatch: ' + name)
    return sums


def find_release(api, tag):
    matches, page = [], 1
    while True:
        rows = api(f'releases?per_page=100&page={page}')
        matches.extend(r for r in rows if r.get('tag_name') == tag)
        if len(rows) < 100:
            break
        page += 1
    if len(matches) > 1:
        raise ValueError('Multiple releases use this tag; refusing ambiguous recovery')
    return matches[0] if matches else None


def localized_changes(version, revision):
    # 只保留已交付修订的原文，续发说明取自本次冻结的原包。
    if version == '3.56.0' and revision == 44:
        return [
            '恢复机翼“翼型”“过渡”“修改”页的“翼型别名”标签，保留用户填写的名称。',
            '加宽几何体浏览器导出 PNG 和 EPS 时的显示区域，减少长名称与右侧图标重叠。',
            'macOS 机翼 EPS 的质量、常规和剖面页共五处按钮改用原字号 Times。三条白字分组标题保留原样。',
            '补齐属性浏览器、工程参数及部分进度提示的中文显示。参数 ID、脚本接口和文件格式不变。',
            '调整 macOS 15 Intel 构建依赖，沿用随包 HTML 帮助。保留官方示例和五份 CC0 整机模型。',
        ]
    if version == '3.57.0' and revision == 3:
        return [
            '补齐概览页起始迎角、侧滑角和马赫数等标签。属性树区分内置分组和同名用户内容。',
            '机翼的翼型页显示“别名”，过渡和修改页显示“翼型别名”。保留用户名称、参数 ID 和文件格式。',
            '加宽几何树静态导出区域，调整 macOS 机翼 EPS 五处按钮的字形。更新随包中文帮助。',
            '加宽机翼“平面形”页顶部四行的数值框，保留原有单位和显示精度。',
            'Linux 和 macOS 构建分开 LibreSSL 安装前缀与暂存目录，保留默认启用的 OpenAxis。',
        ]
    if version == '3.57.1' and revision == 3:
        return [
            '补齐线框页 I、J 两个方向的步长及起止跳过项，概览页显示“起始 ReCref”。',
            '“选择要保存的集合”、集合编辑器和模式页显示中文内置项，同名用户集合保留原文。',
            '沿用机翼“平面形”页加宽的数值框和翼型、翼段别名的中文标签，保留原有显示精度和用户输入。',
            '保留几何树静态导出和 macOS EPS 标签的显示调整。文件格式保持不变。',
        ]
    if version in AIRSHOW_VERSIONS:
        return []
    changes = [
        '界面显示本地化、模型名称持久化边界、中文帮助和运行资源布局修复。',
        '固定 Python/NumPy ABI；Windows 中文 STL 导出和 VSPAERO 路径扫描修复。',
    ]
    if revision >= 2:
        changes += [
            'rc.2 新增：文件选择器标题补译并纳入静态入口扫描；参数窗口和属性对象标题保留用户原名、描述及路径。',
            'rc.2 新增：工程术语按实际上下文审校，保留技术标识和不确定的准确英文；补齐随包来源说明、文档及链接验证。',
        ]
        if version in ('3.54.0', '3.55.0'):
            changes.append('rc.2 新增：接通分割与缝合导出失败提示的显示翻译，错误详情和文件路径保持原样。')
    if revision >= 3:
        changes += [
            'rc.3 新增：寄生阻力组件表、附加阻力汇总及用户参数 Adjust 分组标题保留用户原始名称；固定界面标题仍正常汉化。',
            'rc.3 新增：三条实际布局方法的轻量 C++ 回归，覆盖词典碰撞、中文、空白及特殊字符；不修改模型数据、参数 ID 或接口。',
        ]
    return changes


def packaged_changes(package, tag):
    # 晋级检出的是受审工具。构建已逐字节核对随包文档，只读已验 AMD64 原包中的同版列表。
    with zipfile.ZipFile(package) as archive:
        readme = archive.read(f'{package.stem}/README_zh-CN.md').decode('utf-8')
    sections = re.findall(rf'^## {re.escape(tag)}[ \t]*$(.*?)(?=^## |\Z)', readme, re.M | re.S)
    if len(sections) != 1:
        raise ValueError(f'原包 README_zh-CN.md 须有唯一的 ## {tag} 章节')
    blocks = re.findall(r'^\*\*本地变化\*\*[ \t]*$(.*?)(?=^\*\*|^#|\Z)', sections[0], re.M | re.S)
    if len(blocks) != 1:
        raise ValueError(f'{tag} 须有唯一的“本地变化”小节')
    lines = [line.rstrip() for line in blocks[0].splitlines() if line.strip()]
    if not lines or not lines[0].startswith('- ') or any(not line.startswith(('- ', '  ')) for line in lines):
        raise ValueError(f'{tag} 的“本地变化”须为非空列表，续行缩进两格')
    return '\n'.join(lines)


def release_body(tag, source_sha, repository, linux_gui_reviewed=False, *, reviewed_summary=None, linux_package=None):
    version = validate_inputs(source_sha, tag)
    if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+', repository):
        raise ValueError('Invalid repository')
    upstream, original = upstream_release_notes(version)
    revision = int(tag.rsplit('.', 1)[1])
    source_url = f'https://github.com/{repository}/blob/{source_sha}'
    changes = '\n'.join('- ' + change for change in localized_changes(version, revision))
    if not changes:
        if linux_package is not None:
            changes = packaged_changes(linux_package, tag)
        elif linux_gui_reviewed or reviewed_summary:
            raise ValueError('晋级须从本次 Linux AMD64 原包读取本地变化')
        else:
            changes = '- 本版变化待按原包中的中文说明核对。'
    announcement = (f'[官网公告]({upstream["announcement_url"]})' if upstream['announcement_url'] else
                    f'[官网历史下载页]({upstream["download_url"]})（本版独立公告尚未核实）')
    gui = ('五个平台均经原生构建和包内 CLI、模型读写、分析、Python 导入、依赖与校验检查。'
           'Linux AMD64 原始 ZIP 的主界面、机翼页及模型名称/路径回归已人工抽查；'
           'Windows、macOS 和 Linux ARM64 GUI 未作同范围人工验收。'
           if linux_gui_reviewed else
           '原生构建和 GUI 截图待目视及原包复核；此准备文本本身不代表发布验收通过。')
    launcher = '3.51.x 使用随包 `vsp-zh-CN` 启动器。' if version.startswith('3.51.') else ''
    family_note = ('3.51.2 源码保留早期独立导入历史；对应官方版本的 CHANGELOG 字节一致，'
                   '尚未接续该官方标签的 Git 祖先。\n\n' if version == '3.51.2' else '')
    mac_difference = ('官方此版本 ARM64 下载名使用 macOS 15；本仓按实际 macOS 14 原生目标命名，'
                      '不把二者视为相同二进制。' if version in ('3.54.0', '3.55.0') else
                      'macOS 下载名沿用对应官方版本的平台拼写。')
    models = '- 八个整机示例全部保留。其中三个社区模型的来源标注为 CC BY-SA，具体许可版本尚未查明；再分发或商用前须另行核对，不能据本说明推断已补齐授权。\n\n'
    if version in AIRSHOW_VERSIONS:
        models = '- 五份社区整机示例标注为 CC0，来源见 `Official_Examples/Complete_Aircraft/SOURCES_AND_LICENSES.md`。\n\n'
        mac_difference = '本版 macOS ARM64 与 Intel 构建目标均为 macOS 15。'
    if version == '3.56.0':
        family_note = ('**待确认，阻塞发布**　早期 Linux 汉化候选在连续运行 Python 用例时额外出现过一次未解释的崩溃。'
                       '两版单项通过不能排除该问题。详见本版中文说明。\n\n')
        if reviewed_summary:
            family_note = ('早期 Linux 汉化候选曾在连续运行 Python 用例时额外发生一次未解释的崩溃。'
                           '本次原包的复核范围和限制见下文。\n\n')
    if reviewed_summary:
        gui = reviewed_summary
    if version == '3.57.1':
        family_note = ('官方版本说明列出了 Windows 内嵌窗口遮挡问题的修正。'
                       '汉化界面抽查范围见下文。\n\n')
    rows = '\n'.join(f'| {p["platform"]} | `{asset_name(version, p["platform"])}` |' for p in platforms_for(version))
    return (
        f'OpenVSP {version} 非官方简体中文预发布，汉化修订 `{tag}`。'
        'OpenVSP 原软件版权、作者归属及 NOSA 1.3 许可不变。\n\n'
        f'源码：[`{source_sha}`](https://github.com/{repository}/commit/{source_sha})；官方版本参考：'
        f'[`{upstream["upstream_tag"]}`](https://github.com/OpenVSP/OpenVSP/commit/{upstream["upstream_sha"]})。\n\n'
        + family_note + '## 本地变化\n\n' + changes
        + '\n\n## 下载与校验\n\n| 实际目标 | 文件名 |\n|---|---|\n' + rows + '\n\n'
        '附件仅五个 ZIP 和 `SHA256SUMS.txt`。同一软件版本的不同 rc 可能使用相同 ZIP 基名，'
        '请按标签分目录保存，只与同一 Release 的清单配对。下载全部五包可运行 '
        '`sha256sum -c SHA256SUMS.txt`；只下载一包时计算该文件 SHA-256 并与清单同名行逐字核对。'
        'macOS 可用 `shasum -a 256`，Windows 可用 `Get-FileHash -Algorithm SHA256`。\n\n'
        '对照[官方旧版下载页](https://openvsp.org/download_old.php)：Windows 与 Intel Mac 沿用上游文件名结构并加 `-zh-CN`；'
        '官方 Ubuntu AMD64 为 `.deb`，本仓提供便携 ZIP；Ubuntu ARM64 是本仓新增目标。'
        + mac_difference + '\n\n'
        '## 安装、兼容性与限制\n\n'
        f'- 校验后完整解压，保留运行资源目录。Linux 需要中文字体。{launcher}\n'
        '- Linux Python 3.12，Windows/macOS Python 3.11；NumPy 1.26.4，依赖约束 `<2`。使用 Python API 前按随包 requirements 配置独立环境。\n'
        '- macOS 使用本地 ad-hoc 签名，尚未公证。平台名描述实际构建目标，不额外宣称未测试的旧系统兼容性。\n'
        + models + '## 验证范围\n\n' + gui + '\n\n'
        f'[使用说明与技术验证]({source_url}/README_zh-CN.md)。'
        + (f'[第三方内容与社区模型来源]({source_url}/THIRD_PARTY_NOTICES.md)。' if revision >= 2 else
           f'[社区模型来源记录]({source_url}/examples/Complete_Aircraft/SOURCES_AND_LICENSES.md)。')
        + '\n\n## 上游版本说明（全文）\n\n'
        '官方仓库在本次核查时没有 GitHub Release 条目；以下完整保留对应官方标签 `CHANGELOG.md` 的版本章节。'
        '其中作者口吻、工具及 AI 开发叙述均为上游作者原文，不是本地化维护者的成果声明。'
        '原文中指向不存在 GitHub Release 的历史链接也原样保留，请使用下列官网公告和固定源码链接核对。\n\n'
        f'{announcement} · '
        f'[完整原始 CHANGELOG 与精确提交]({upstream["source_url"]}) · '
        f'[上游 NOSA 1.3 许可]({upstream["license_url"]})\n\n'
        '<details>\n<summary>展开上游作者原文</summary>\n\n' + original + '\n</details>\n'
    )


class GitHub:
    def __init__(self, repository):
        if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+', repository):
            raise ValueError('Invalid repository')
        self.repository = repository

    def api(self, path, method='GET', data=None, missing=False):
        result = subprocess.run(['gh', 'api', f'repos/{self.repository}/{path}', '--method', method,
                                 *(['--input', '-'] if data is not None else [])],
                                input=json.dumps(data).encode() if data is not None else None,
                                capture_output=True)
        if result.returncode:
            if missing and b'HTTP 404' in result.stderr:
                return None
            raise RuntimeError(f'GitHub {method} {path} failed; no destructive recovery attempted')
        return json.loads(result.stdout) if result.stdout else None

    def upload(self, release, path):
        url = release['upload_url'].split('{')[0]
        prefix = f'https://uploads.github.com/repos/{self.repository}/releases/'
        if not url.startswith(prefix):
            raise ValueError('Unexpected GitHub upload destination')
        subprocess.run(['gh', 'api', url + '?name=' + quote(path.name, safe=''), '--method', 'POST',
                        '--header', 'Content-Type: application/octet-stream', '--input', str(path)],
                       check=True, stdout=subprocess.DEVNULL)

    def download(self, asset, path):
        with path.open('wb') as output:
            subprocess.run(['gh', 'api', f'repos/{self.repository}/releases/assets/{asset["id"]}',
                            '--header', 'Accept: application/octet-stream'], check=True, stdout=output)


def validate_gui_review(directory, version, review):
    if not isinstance(review, dict):
        raise ValueError('A hash-bound Linux GUI review is required before publication')
    linux_package = directory / asset_name(version, 'Ubuntu-24.04_amd64')
    for key, path in (
            ('manifest_sha256', directory / 'SHA256SUMS.txt'),
            ('linux_gui_sha256', linux_package)):
        if not re.fullmatch(r'[0-9a-f]{64}', review.get(key, '')) or review[key] != digest(path):
            raise ValueError('GUI acceptance hash does not match the exact original build')
    note = review.get('validation_note', '').strip()
    if not note or len(note) > 6000:
        raise ValueError('A concise actual Linux GUI review note is required')
    return linux_package


REVIEW_DIR = Path(__file__).resolve().parents[1] / 'docs/release-reviews'


def reviewed_summary(version, source_sha, tag, review):
    # 公开说明只取受审主线的同批记录。表单的 validation_note 留在 CI。
    path = REVIEW_DIR / (tag + '.json')
    if not path.is_file() or not review:
        reason = '缺少早期异常及本批原包复核' if version == '3.56.0' else '缺少本批原包复核'
        raise ValueError(f'{version} 暂停晋级：{reason}')
    record = json.loads(path.read_bytes())
    keys = ('build_run_id', 'evidence_sha256', 'manifest_sha256', 'linux_gui_sha256')
    identity = dict(source_sha=source_sha, tag=tag, **{k: review.get(k) for k in keys})
    # 已交付的 3.56.0 记录没有尝试次数字段，只认可首次。新记录直接匹配实际尝试。
    if version != '3.56.0':
        identity['run_attempt'] = review.get('run_attempt')
    elif review.get('run_attempt') != 1:
        raise ValueError('3.56.0 暂停晋级：原构建必须是首次尝试')
    if not all(identity.values()) or record.get('build') != identity:
        raise ValueError(f'{version} 暂停晋级：原构建或原包记录不符')
    if not record.get('summary', '').strip():
        raise ValueError(f'{version} 暂停晋级：缺少历史复核或公开说明')
    if version != '3.56.0':
        return record['summary']
    # 独立核对两版连续前 232 项后先归档配对凭据，再与最终五包审阅记录交叉核对。
    prefix = REVIEW_DIR / (tag + '.prefix.json')
    receipt = dict(tag=tag, source_sha=source_sha, build_run_id=review['build_run_id'],
                   linux_gui_sha256=review['linux_gui_sha256'], history_sha256=record.get('history_sha256'),
                   paired_232_sha256=record.get('paired_232_sha256'),
                   independent_review_sha256=record.get('independent_review_sha256'))
    if not all(receipt.values()) or not prefix.is_file() or json.loads(prefix.read_bytes()) != receipt:
        raise ValueError('3.56.0 暂停晋级：连续对照或独立复核与原包不符')
    return record['summary']


def publish(client, directory, source_sha, tag, review=None):
    version = validate_inputs(source_sha, tag)
    summary = None
    if next_public_tag(version):
        previous_delivery(version)
        summary = reviewed_summary(version, source_sha, tag, review)
    verify_manifest(directory, version)
    linux_package = validate_gui_review(directory, version, review)
    title = f'OpenVSP {version} 简体中文版（RC {tag.rsplit(".", 1)[1]}）'
    body = release_body(tag, source_sha, client.repository, linux_gui_reviewed=True,
                        reviewed_summary=summary, linux_package=linux_package)
    files = {p.name: p for p in directory.iterdir()}
    release = find_release(client.api, tag)
    if release and (not release.get('draft') or not release.get('prerelease')):
        raise ValueError('Published or non-prerelease release is immutable')
    ref_path = 'git/ref/tags/' + quote(tag, safe='')
    ref = client.api(ref_path, missing=True)
    if ref is not None:
        if ref['object'].get('type') != 'commit' or ref['object'].get('sha') != source_sha:
            raise ValueError('Existing tag does not match the exact source')
    else:
        if release:
            raise ValueError('Existing draft has lost its source tag')
        client.api('git/refs', 'POST', {'ref': 'refs/tags/' + tag, 'sha': source_sha})
    if release is None:
        release = client.api('releases', 'POST', dict(tag_name=tag, target_commitish=source_sha,
                                                     name=title, body=body, draft=True,
                                                     prerelease=True, make_latest='false'))
    def guarded(draft=True):
        current = client.api(f'releases/{release["id"]}')
        ref_now = client.api(ref_path)
        if (current.get('draft') is not draft or current.get('prerelease') is not True or current.get('tag_name') != tag
                or current.get('target_commitish') != source_sha
                or ref_now.get('object', {}).get('type') != 'commit'
                or ref_now.get('object', {}).get('sha') != source_sha):
            raise ValueError('Draft/source identity changed; refusing further mutations')
        if current.get('name') != title or (current.get('body') or '').replace('\r\n', '\n') != body:
            raise ValueError('Conflicting draft or public title and notes')
        return current

    def asset_ids(current):
        # 下载次数会随回读变化，比较附件身份而非整个 API 响应。
        return sorted((a['name'], a['id']) for a in current['assets'])

    def read_back(checked, current):
        # 只读取预期的六件附件。草稿和公开页都用原始构建字节验收。
        names = [asset['name'] for asset in current['assets']]
        if len(names) != len(files) or set(names) != files.keys():
            raise ValueError('Uploaded asset set is incomplete or unexpected')
        for asset in current['assets']:
            path = checked / asset['name']
            client.download(asset, path)
            if digest(path) != digest(files[asset['name']]):
                raise ValueError('Downloaded asset differs from the verified build')
        verify_manifest(checked, version)
        subprocess.run(['sha256sum', '-c', 'SHA256SUMS.txt'], cwd=checked, check=True)

    with tempfile.TemporaryDirectory(prefix='native-release-readback-') as temp:
        checked = Path(temp)
        current = guarded()
        names = [asset['name'] for asset in current['assets']]
        if len(names) != len(set(names)) or set(names) - files.keys():
            raise ValueError('Unexpected or duplicate draft assets; never delete or replace')
        # Resume by downloading existing assets, never by trusting API digest alone.
        for asset in current['assets']:
            path = checked / asset['name']
            client.download(asset, path)
            if digest(path) != digest(files[asset['name']]):
                raise ValueError('Draft bytes differ; refusing to replace assets or skip the reserved revision')
        for name in sorted(files.keys() - set(names)):
            guarded()
            client.upload(release, files[name])
        current = guarded()
        read_back(checked, current)
        if asset_ids(guarded()) != asset_ids(current):
            raise ValueError('Draft assets changed during read-back')
        # This is the sole publication mutation, after complete remote read-back.
        result = client.api(f'releases/{release["id"]}', 'PATCH',
                            dict(name=title, body=body, draft=False, prerelease=True, make_latest='false'))
        if result.get('draft') or not result.get('prerelease'):
            raise ValueError('Publication state is unconfirmed; inspect the release before retrying')
        public = guarded(draft=False)
        if asset_ids(public) != asset_ids(current):
            raise ValueError('Public assets changed after publication')
        read_back(checked, public)
        return public


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['prepare'])
    parser.add_argument('--artifacts', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--evidence', type=Path, required=True)
    args = parser.parse_args()
    source, tag = os.environ['SOURCE_SHA'], os.environ['NEW_TAG']
    if not args.artifacts:
        parser.error('--artifacts is required')
    prepare_assets(args.artifacts, args.output, source, tag, os.environ['GITHUB_RUN_ID'], os.environ['GITHUB_SHA'])
    evidence = dict(schema=1, source_sha=source, tag=tag, run_id=os.environ['GITHUB_RUN_ID'],
                    workflow_sha=os.environ['GITHUB_SHA'], manifest_sha256=digest(args.output / 'SHA256SUMS.txt'),
                    reports=[json.loads(p.read_text(encoding='utf-8')) for p in sorted(args.artifacts.rglob('verification.json'))])
    args.evidence.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('All five native targets passed; exact final filenames are covered by SHA256SUMS.txt. GUI review and promotion remain separate.')



if __name__ == '__main__':
    main()
