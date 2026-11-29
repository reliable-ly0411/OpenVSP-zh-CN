#!/usr/bin/env python3
"""Test newly built native releases; technical evidence remains in CI artifacts."""
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile

from native_356_contract import environment_requested, policy_record, preserve_static_openmp_notices
from check_source_worktree import require_clean_source
from backfill_package import verify as verify_package
from backfill_verify import (EXECUTABLES, audit_native, bundle_mac, cli_help, digest,
                             install_legacy_fonts, minimum_macos, privacy_scan,
                             python_smoke, run)
from native_functional import (CLI_BASENAME, CLI_INPUT_SUFFIXES, FAILURE_REASONS,
                               FUNCTIONAL_SCRIPT, PASS_MARKERS, FunctionalCheckError,
                               verify_cli_history, verify_functional_outputs)
from native_plan import MACOS_15_ARM64, REQUIRED_CHECKS, asset_name, platform_for, validate_source


# Cross-process contract for the version-independent AngelScript boundary smoke.
# Python checks the actual Unicode directory entry, so a legacy Windows code-page
# roundtrip cannot hide a file created under a different, mojibake filename.
BOUNDARY_MODEL_FILENAME = 'Wing Design 100% 中文.vsp3'
BOUNDARY_MODEL_NAMES = (
    'Wing', 'Fuselage', 'CG', 'Pod_3', '主翼', '用户模型_7',
    'Export', 'Cancel', '机翼', '取消', 'Wing &amp; Body',
    # ParmContainer::SetName removes '/' by default, before any persistence occurs.
    'Wing  Fuselage: Export_100%', '@b@.Wing|Left:Right', 'Wing&Body_1',
)
def ubuntu_parity_requested(profile, sha, version, target, arch, machine, os_release):
    if profile is None:
        return False
    if (profile, sha, version, target, arch, machine) != (
            'ubuntu-24.04-amd64-upstream-3.56.0',
            'abd763fe3dfce1b5fd43dd09ae5bb31d4ea19930',
            '3.56.0', 'Ubuntu-24.04_amd64', 'x86_64', 'x86_64') or (
            os_release.get('ID'), os_release.get('VERSION_ID')) != ('ubuntu', '24.04'):
        raise ValueError('Parity verification is limited to the sealed native Ubuntu QA candidate')
    return True


def verify_requirements_input(packaged, official=None):
    if official is None:
        if 'numpy==1.26.4' not in packaged.decode('utf-8'):
            raise ValueError('Packaged requirements do not pin the build NumPy ABI')
        return
    prefix = b'blob ' + str(len(official)).encode('ascii') + b'\0'
    if hashlib.sha1(prefix + official).hexdigest() != '2572555874f9fb1aeb913cc08997a3f2e5b5d065':
        raise ValueError('Wrong official requirements source')
    if packaged != official:
        raise ValueError('Packaged requirements differ from stock OpenVSP 3.56.0')


BOUNDARY_PARITY_REPLACEMENTS = {'Wing &amp; Body': 'Wing + Body', 'Wing&Body_1': 'Wing-Body_1'}


def parity_boundary_fixture(script, scratch):
    text = script.read_text(encoding='utf-8')
    for old, new in BOUNDARY_PARITY_REPLACEMENTS.items():
        if text.count('"' + old + '"') != 1:
            raise ValueError('Source-bound fixture is not recognized')
        text = text.replace('"' + old + '"', '"' + new + '"')
    output = Path(scratch) / script.name
    output.write_text(text, encoding='utf-8')
    return output


SMOKE_SCRIPTS = {
    'backfill_smoke.as': ('LOCALIZATION_SMOKE_PASS', 'LOCALIZATION_SMOKE_FAIL'),
    'localization_boundary_smoke.as': ('LOCALIZATION_BOUNDARIES_PASS', 'LOCALIZATION_BOUNDARIES_FAIL'),
    'localization_resources_smoke.as': ('LOCALIZATION_RESOURCES_PASS', 'LOCALIZATION_RESOURCES_FAIL'),
    FUNCTIONAL_SCRIPT: ('NATIVE_FUNCTIONAL_PASS', 'NATIVE_FUNCTIONAL_FAIL'),
}
TOOLING_SMOKE_SCRIPTS = {'backfill_smoke.as', FUNCTIONAL_SCRIPT}


def smoke_script_path(name, source, tooling_scripts):
    if name not in SMOKE_SCRIPTS:
        raise ValueError('Unknown native smoke script')
    # Shared API/functional checks belong to pinned workflow tooling; older
    # reviewed sources predate them. Family-specific checks stay source-bound.
    directory = tooling_scripts if name in TOOLING_SMOKE_SCRIPTS else source / 'scripts'
    script = directory / name
    if not script.is_file():
        origin = 'tooling' if name in TOOLING_SMOKE_SCRIPTS else 'source'
        raise ValueError('Missing mandatory ' + origin + ' smoke script: ' + name)
    return script


def smoke_markers(output, script):
    success, failure = SMOKE_SCRIPTS[script]
    if script == FUNCTIONAL_SCRIPT:
        lines = {line.strip() for line in output.splitlines()}
        # All three exact markers are mandatory. Any FAIL in the captured
        # functional output fails closed; its surrounding values are never copied.
        return all(marker in lines for marker in PASS_MARKERS), 'FAIL' in output
    return success in output, failure in output


def smoke_failure_report(output, script, exit_code, category=None):
    """Classify captured output without retaining paths, model names or arbitrary text."""
    if isinstance(output, bytes):
        output = output.decode('utf-8', errors='replace')
    output = output or ''
    success_seen, failure_seen = smoke_markers(output, script)
    codes = []
    for code, pattern in (
            ('missing-symbol', r'No matching symbol'),
            ('missing-signature', r'No matching signatures?'),
            ('compile-error', r'\b(?:ERR|Error)\s*:'),
            ('script-exception', r'\b(?:exception|execution aborted)\b'),
            ('xml-entity-error', r'unterminated entity reference')):
        if re.search(pattern, output, re.IGNORECASE):
            codes.append(code)
    locations = sorted({(int(row), int(column)) for row, column in re.findall(
        r'\((\d+),\s*(\d+)\)\s*:\s*(?:ERR|Error)\b', output, re.IGNORECASE)})[:20]
    # Only fixed API spellings may be emitted; never copy a symbol supplied by output.
    allowed = ('abs', 'FindGeoms', 'FindGeomsWithName', 'GetGeomName', 'GetParm',
               'GetParmVal', 'GetNumTotalErrors', 'ReadVSPFile', 'SetGeomName',
               'SetParmVal', 'WriteVSPFile', 'ExportFile', 'ComputeCompGeom',
               'WriteResultsCSVFile', 'ExecAnalysis', 'GetDoubleResults', 'GetAllDataNames')
    missing = [symbol for symbol in allowed if re.search(
        r"No matching symbol\s+'" + symbol + r"'", output, re.IGNORECASE)]
    boundary_categories = []
    if script == 'localization_boundary_smoke.as':
        lines = {line.strip() for line in output.splitlines()}
        boundary_categories = [reason for reason in (
            'set_name', 'count', 'reloaded_name', 'lookup', 'parameter', 'api_error')
            if 'LOCALIZATION_BOUNDARIES_FAIL:' + reason in lines]
    functional_categories = []
    if script == FUNCTIONAL_SCRIPT:
        lines = {line.strip() for line in output.splitlines()}
        functional_categories = [reason for reason in FAILURE_REASONS
                                 if 'NATIVE_FUNCTIONAL_FAIL:' + reason in lines]
    if category is None:
        category = ('script-reported-failure' if failure_seen else
                    'angelscript-compile-error' if 'compile-error' in codes else
                    'process-nonzero-exit' if exit_code else 'missing-success-marker')
    return dict(schema=1, command='vspscript', script=script, category=category,
                exit_code=exit_code, success_marker_seen=success_seen,
                failure_marker_seen=failure_seen, diagnostic_codes=codes,
                compile_locations=[dict(row=row, column=column) for row, column in locations],
                known_missing_symbols=missing, boundary_failure_categories=boundary_categories,
                functional_failure_categories=functional_categories,
                missing_functional_markers=[marker for marker in PASS_MARKERS
                    if marker not in {line.strip() for line in output.splitlines()}]
                    if script == FUNCTIONAL_SCRIPT else [],
                output_bytes=len(output.encode('utf-8')),
                contains_output_values=False, binary_uploaded=False)


def run_script_smoke(executable, script, scratch, env, diagnostics):
    name = script.name
    if name not in SMOKE_SCRIPTS:
        raise ValueError('Unknown native smoke script')
    try:
        output = run(executable, '-script', script, cwd=scratch, env=env)
    except subprocess.CalledProcessError as error:
        report = smoke_failure_report(error.output, name, error.returncode)
    except subprocess.TimeoutExpired as error:
        report = smoke_failure_report(error.output, name, None, 'timeout')
    except OSError:
        report = smoke_failure_report('', name, None, 'launcher-unavailable')
    else:
        success_seen, failure_seen = smoke_markers(output, name)
        if success_seen and not failure_seen:
            return output
        report = smoke_failure_report(output, name, 0)
    emit_smoke_failure(report, diagnostics)


def emit_smoke_failure(report, diagnostics):
    diagnostics.mkdir(parents=True, exist_ok=True)
    (diagnostics / 'runtime.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print('Native smoke diagnosis: ' + json.dumps(report, sort_keys=True))
    raise ValueError('Packaged ' + report['command'] + ' smoke failed: ' + report['script'] + '; ' + report['category']
                     + '; see value-free runtime.json') from None


def emit_solver_failure(output, exit_code, category, diagnostics, disk_reason=None):
    report = smoke_failure_report(output, FUNCTIONAL_SCRIPT, exit_code, category)
    report.update(command='vspaero', phase='direct-cli')
    # The direct solver has no fixture PASS protocol. Its exit status and fresh
    # on-disk history are separate from the AngelScript/API markers and CSV.
    report.pop('success_marker_seen')
    report.pop('missing_functional_markers')
    report['functional_failure_categories'] = [disk_reason] if disk_reason else []
    emit_smoke_failure(report, diagnostics)


def run_solver_cli(executable, api_directory, scratch, env, diagnostics):
    directory = scratch / 'functional-cli'
    try:
        directory.mkdir()
    except OSError:
        emit_solver_failure('', None, 'functional-output-invalid', diagnostics, 'cli-workspace-not-fresh')
    # Never reuse a positive history from ExecAnalysis. Copy only the three
    # documented inputs, including the VKEY required by all five source families.
    for suffix in CLI_INPUT_SUFFIXES:
        filename = CLI_BASENAME + suffix
        source = api_directory / filename
        if source.is_symlink() or not source.is_file():
            emit_solver_failure('', None, 'functional-output-invalid', diagnostics, 'cli-input-file-missing')
        try:
            shutil.copyfile(source, directory / filename)
        except OSError:
            emit_solver_failure('', None, 'functional-output-invalid', diagnostics, 'cli-input-file-invalid')
    try:
        output = run(executable, '-omp', '1', directory / CLI_BASENAME,
                     cwd=directory, env=dict(env, OMP_NUM_THREADS='1'))
    except subprocess.CalledProcessError as error:
        emit_solver_failure(error.output, error.returncode, 'process-nonzero-exit', diagnostics)
    except subprocess.TimeoutExpired as error:
        emit_solver_failure(error.output, None, 'timeout', diagnostics)
    except OSError:
        emit_solver_failure('', None, 'launcher-unavailable', diagnostics)
    if 'FAIL' in output:
        emit_solver_failure(output, 0, 'solver-reported-failure', diagnostics)
    try:
        result = verify_cli_history(directory)
    except FunctionalCheckError as error:
        emit_solver_failure('', 0, 'functional-output-invalid', diagnostics, error.category)
    return dict(result, exit_code=0)


def run_functional_smoke(executable, script, scratch, env, diagnostics):
    if script.name != FUNCTIONAL_SCRIPT:
        raise ValueError('Functional check requires the pinned functional script')
    # Results/CSV writes can fail without an API error in upstream. A fresh
    # directory plus independent file validation prevents stale result acceptance.
    directory = scratch / 'functional-smoke'
    try:
        directory.mkdir()
    except OSError:
        report = smoke_failure_report('', FUNCTIONAL_SCRIPT, None, 'functional-output-invalid')
        report['functional_failure_categories'] = ['workspace-not-fresh']
        emit_smoke_failure(report, diagnostics)
    output = run_script_smoke(executable, script, directory, env, diagnostics)
    try:
        result = verify_functional_outputs(directory)
    except FunctionalCheckError as error:
        report = smoke_failure_report(output, FUNCTIONAL_SCRIPT, 0,
                                      'functional-output-invalid')
        report['functional_failure_categories'] = [error.category]
        emit_smoke_failure(report, diagnostics)
    solver = executable.with_name('vspaero.exe' if executable.suffix.lower() == '.exe' else 'vspaero')
    result['vspaero_cli'] = run_solver_cli(solver, directory, scratch, env, diagnostics)
    return result


def verify_boundary_output(directory, expected_names=BOUNDARY_MODEL_NAMES):
    model = Path(directory) / BOUNDARY_MODEL_FILENAME
    if not model.is_file() or model.is_symlink():
        raise ValueError('Native model did not preserve the exact Unicode filename')
    try:
        root = ET.fromstring(model.read_bytes())
    except ET.ParseError as error:
        raise ValueError('Native boundary model is not valid XML') from error
    names = [node.text or '' for node in root.findall('Vehicle/Geom/ParmContainer/Name')]
    if sorted(names) != sorted(expected_names):
        raise ValueError('Persisted model names differ from the boundary smoke contract')
    return dict(unicode_filename='verified', persisted_names=len(names), xml='verified')


def audit_windows(root, architecture):
    import pefile
    if architecture != 'x86_64':
        raise ValueError('Only native Windows x64 is supported')
    records = []
    packaged = {p.name.lower(): p for p in root.rglob('*') if p.is_file() and p.suffix.lower() == '.dll'}
    system = Path(os.environ['SystemRoot']) / 'System32'
    for path in sorted(root.rglob('*')):
        if not path.is_file() or path.suffix.lower() not in ('.exe', '.dll', '.pyd'):
            continue
        binary = pefile.PE(str(path), fast_load=True)
        if binary.FILE_HEADER.Machine != 0x8664:
            raise ValueError('Unexpected PE architecture: ' + path.name)
        binary.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_IMPORT'],
                                                   pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_DELAY_IMPORT']])
        imports = sorted({entry.dll.decode('ascii') for attr in ('DIRECTORY_ENTRY_IMPORT', 'DIRECTORY_ENTRY_DELAY_IMPORT')
                          for entry in getattr(binary, attr, [])})
        binary.close()
        for library in imports:
            key = library.lower()
            if key in packaged or key.startswith(('api-ms-win-', 'ext-ms-win-')) or (system / library).is_file():
                continue
            if re.fullmatch(r'python3\d+\.dll', key) and (Path(sys.base_prefix) / library).is_file():
                continue
            raise ValueError('Unresolved Windows runtime dependency: ' + library)
        records.append({'file': path.relative_to(root).as_posix(), 'type': 'PE32+ AMD64', 'dependencies': imports})
    names = {r['file'] for r in records}
    if not all(name + '.exe' in names for name in EXECUTABLES):
        raise ValueError('Missing Windows executable')
    if not any(Path(name).name.startswith('_vsp.') for name in names):
        raise ValueError('Windows Python extension was omitted')
    return records


def installed_module_directory(module, venv):
    # Compare real filesystem locations, not lexical spellings of temp paths.
    # Resolve the file itself before taking its parent: a module-file symlink
    # inside the venv must not hide an import from outside the venv.
    try:
        module = Path(module).resolve(strict=True)
        venv = Path(venv).resolve(strict=True)
    except (OSError, RuntimeError):
        raise ValueError('Fresh runtime venv import paths cannot be resolved') from None
    if not module.is_file() or not venv.is_dir():
        raise ValueError('Fresh runtime venv import paths have invalid types')
    installed = module.parent
    if not installed.is_relative_to(venv):
        raise ValueError('Import escaped the fresh runtime venv')
    return installed



def fresh_import_diagnostic(output):
    """Return fixed diagnostic tokens only; never include child text."""
    if not isinstance(output, str):
        return []
    hints = (
        ('A module that was compiled using NumPy 1.x', 'numpy-1x-build-warning'),
        ('_ARRAY_API not found', 'numpy-array-api-missing'),
        ('numpy.core.multiarray failed to import', 'numpy-multiarray-import-failed'),
        ('numpy.dtype size changed', 'numpy-dtype-size-mismatch'),
        ('cannot open shared object file', 'shared-library-open-failed'),
        ('undefined symbol:', 'undefined-native-symbol'),
        ('No module named ', 'python-module-missing'),
        ('wrong ELF class', 'elf-class-mismatch'),
    )
    result = [label for needle, label in hints if needle in output]
    kinds = ('ImportError', 'ModuleNotFoundError', 'AttributeError', 'OSError',
             'RuntimeError', 'SystemError', 'ValueError')
    terminal = None
    for line in output.splitlines():
        line = line.strip()
        matches = (kind for kind in kinds if line.startswith(kind + ':'))
        terminal = next(matches, terminal)
    if terminal is not None:
        result.append('exception:' + terminal)
    return result


def fresh_requirements(root, version, scratch, env, official=None):
    # Building wheels is allowed to create metadata only in this disposable copy.
    installation = Path(scratch) / 'install-source'
    shutil.copytree(root / 'python', installation)
    requirements = installation / 'requirements.txt'
    verify_requirements_input(requirements.read_bytes(), official)
    if official is not None:
        env = dict(env)
        for key in ('PIP_CONSTRAINT', 'PIP_BUILD_CONSTRAINT', 'PIP_REQUIREMENT'):
            env.pop(key, None)
        env['PIP_CONFIG_FILE'] = os.devnull
    venv = Path(scratch) / 'runtime-venv'
    subprocess.run([sys.executable, '-m', 'venv', str(venv)], check=True, env=env, timeout=180)
    interpreter = venv / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
    subprocess.run([str(interpreter), '-m', 'pip', 'install', '--disable-pip-version-check', '-r', 'requirements.txt'],
                   cwd=installation, check=True, env=env, timeout=1800)
    subprocess.run([str(interpreter), '-m', 'pip', 'check'], check=True, env=env, timeout=180)
    code = ('import json,numpy,openvsp,sys; '
            'print(json.dumps(dict(version=openvsp.GetVSPVersion(),numpy=numpy.__version__, '
            'python=sys.version.split()[0],module=openvsp.__file__)))')
    try:
        checked = json.loads(run(interpreter, '-c', code, cwd=scratch, env=env).strip().splitlines()[-1])
    except subprocess.CalledProcessError as error:
        if official is not None:
            lines = fresh_import_diagnostic(error.output)
            print('Fresh stock Python import failed (sanitized): '
                  + json.dumps(lines or ['No terminal exception line captured']), flush=True)
        raise
    if version not in checked['version'] or (official is None and checked['numpy'] != '1.26.4'):
        raise ValueError('Fresh requirements installation imports the wrong ABI/version')
    installed = installed_module_directory(checked.pop('module'), venv)
    extensions = python_smoke(installed, version, scratch, env, interpreter=interpreter)
    return dict(**checked, pip_check='passed', extensions=extensions)


def make_archive(root, archive):
    if os.name == 'nt':
        with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            for path in sorted(root.rglob('*')):
                if path.is_file():
                    z.write(path, root.name + '/' + path.relative_to(root).as_posix())
    else:
        run('zip', '-q', '-r', '-y', archive, root.name, cwd=root.parent)


def main():
    stage, source, output = map(lambda x: Path(x).resolve(), sys.argv[1:])
    source_sha, tag = os.environ['BACKFILL_SHA'], os.environ['BACKFILL_TAG']
    version = validate_source(source, source_sha, tag)
    roots = list(stage.iterdir())
    if len(roots) != 1 or not roots[0].is_dir():
        raise ValueError('Expected one extracted package root')
    root = roots[0]
    mac, windows = sys.platform == 'darwin', os.name == 'nt'
    native_platform, arch = os.environ['BACKFILL_PLATFORM'], os.environ['BACKFILL_ARCH']
    expected_python = os.environ['BACKFILL_PYTHON']
    profile = os.environ.get('OPENVSP_QA_PARITY_PROFILE')
    stock_native = environment_requested(source)
    if stock_native and profile is not None:
        raise ValueError('Legacy QA and new native source profiles are mutually exclusive')
    parity = stock_native or ubuntu_parity_requested(profile, source_sha, version, native_platform, arch, platform.machine(),
                                     platform.freedesktop_os_release() if profile is not None else {})
    official = (source / 'src/python_api/packages/requirements.txt').read_bytes() if parity else None
    if parity:
        import numpy
        build_numpy = os.environ.get('OPENVSP_QA_NUMPY_BUILD_VERSION', '')
        if build_numpy != numpy.__version__ or not re.fullmatch(r'[0-9][0-9A-Za-z.+!-]*', build_numpy):
            raise ValueError('Recorded build NumPy must match the native build interpreter')
    target = platform_for(version, native_platform)
    if (arch, expected_python) != (target['arch'], target['python']):
        raise ValueError('Build architecture/Python does not match the versioned package target')
    if native_platform == MACOS_15_ARM64 and (
            not mac or platform.machine() != arch or platform.mac_ver()[0].split('.')[0] != '15'):
        raise ValueError('macOS 15 ARM64 target requires the actual native macOS 15 ARM64 host')
    archive_name = asset_name(version, native_platform)
    if '.'.join(map(str, sys.version_info[:2])) != expected_python:
        raise ValueError('Build interpreter does not match package contract')
    notices = {}
    if mac:
        # One closure is shared by CLI binaries and the installable Python package.
        # Keep it inside the module so pip's wheel relocation remains self-contained.
        module = root / 'python/openvsp/openvsp'
        _, notices = bundle_mac(root, destination=module / 'lib')
        if stock_native and arch == 'x86_64':
            preserve_static_openmp_notices(root, run('brew', '--prefix', 'libomp').strip(), notices)
        if (root / 'third-party-licenses').exists():
            shutil.copytree(root / 'third-party-licenses', module / 'third-party-licenses', dirs_exist_ok=True)
        shutil.copyfile(root / 'third-party-dependencies.json', module / 'third-party-dependencies.json')
    fonts = install_legacy_fonts(root, version, not (mac or windows))
    records = audit_windows(root, arch) if windows else audit_native(root, arch, mac)
    minimum = minimum_macos(records, platform.mac_ver()[0], native_platform) if mac else None
    diagnostics = Path(os.environ['GITHUB_WORKSPACE']) / 'diagnostics'
    with tempfile.TemporaryDirectory(prefix='openvsp-smoke-') as temp:
        scratch = Path(temp)
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONUTF8='1')
        for key in ('DISPLAY', 'DYLD_LIBRARY_PATH', 'LD_LIBRARY_PATH', 'PYTHONPATH', 'PYTHONHOME'):
            env.pop(key, None)
        # A clean home also prevents a developer's CustomScripts masking missing resources.
        clean_home = scratch / 'home'; clean_home.mkdir()
        env.update(HOME=str(clean_home), USERPROFILE=str(clean_home))
        suffix = '.exe' if windows else ''
        cli = cli_help(root / ('vsp' + suffix), version, scratch, env, diagnostics, not (mac or windows))
        for name in SMOKE_SCRIPTS:
            if name == FUNCTIONAL_SCRIPT:
                continue
            script = smoke_script_path(name, source, Path(__file__).parent)
            if parity and name == 'localization_boundary_smoke.as':
                script = parity_boundary_fixture(script, scratch)
            run_script_smoke(root / ('vspscript' + suffix), script, scratch, env, diagnostics)
        expected = tuple(BOUNDARY_PARITY_REPLACEMENTS.get(name, name) for name in BOUNDARY_MODEL_NAMES)
        boundary_file = verify_boundary_output(scratch, expected if parity else BOUNDARY_MODEL_NAMES)
        if parity:
            boundary_file['xml_entity_cases'] = 'not exercised; official upstream code retained'
        functional = run_functional_smoke(root / ('vspscript' + suffix),
            smoke_script_path(FUNCTIONAL_SCRIPT, source, Path(__file__).parent), scratch, env, diagnostics)
        windows_stl = None
        if stock_native and windows:
            from native_356_windows import verify_stl_modes
            windows_stl = verify_stl_modes(root / 'vspscript.exe',
                Path(__file__).parent / 'native_356_stl_smoke.as', scratch, env)
            # Preserve the actual output records before later packaging checks,
            # so an unrelated failure cannot discard the real mode evidence.
            evidence_dir = source.parent / 'unicode-evidence'
            evidence_dir.mkdir(exist_ok=True)
            (evidence_dir / 'stl-modes.json').write_text(json.dumps(dict(
                source_sha=source_sha, executable_sha256=digest(root / 'vspscript.exe'),
                script_sha256=digest(Path(__file__).parent / 'native_356_stl_smoke.as'),
                modes=windows_stl), ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        extensions = python_smoke(root, version, scratch, env)
        installed = fresh_requirements(root, version, scratch, env, official)
        if not (mac or windows):
            gui = Path(os.environ['GITHUB_WORKSPACE']) / 'gui-input'; gui.mkdir(exist_ok=True)
            shutil.copyfile(scratch / 'localization-smoke.vsp3', gui / 'localization-smoke.vsp3')
    prefixes = []
    for value in (os.environ['GITHUB_WORKSPACE'], str(Path.home())):
        for variant in (value, value.replace('\\', '/'), value.replace('/', '\\')):
            prefixes.extend([variant.encode(), variant.encode('utf-16le')])
    privacy_scan(root, prefixes, diagnostics, mac)
    output.mkdir(parents=True, exist_ok=True)
    archive = output / archive_name
    make_archive(root, archive)
    source_files = verify_package(archive, source, runtime_resources=True, windows_git_bytes=stock_native)
    with zipfile.ZipFile(archive) as z:
        if z.testzip():
            raise ValueError('Final ZIP integrity failure')
    clean = not run('git', '-C', source, 'status', '--porcelain', '--untracked-files=no').strip()
    if not clean:
        raise ValueError('Package generation modified tracked source files')
    worktree_clean = require_clean_source(source)
    report = dict(schema=2, tag=tag, source_sha=source_sha, version=version,
                  platform=native_platform, architecture=arch, python=expected_python,
                  workflow_sha=os.environ['GITHUB_SHA'], run_id=os.environ['GITHUB_RUN_ID'],
                  archive=archive_name, sha256=digest(archive), bytes=archive.stat().st_size,
                  checks=sorted(REQUIRED_CHECKS), native=records, third_party_licenses=notices,
                  cli_help=cli, python_extensions=extensions, requirements_install=installed,
                  filesystem_boundary=boundary_file,
                  functional_smoke=functional,
                  macos_minimum=minimum, legacy_gui_fonts=fonts, verified_source_files=source_files,
                  source_tracked_files_clean=clean,
                  source_worktree_clean=worktree_clean,
                  gui_review='pending visual review; screenshots alone do not establish acceptance',
                  macos_signing='ad-hoc only; not Developer ID signed or notarized' if mac else None)
    if stock_native:
        report['source_policy'] = policy_record()
        if native_platform == 'win64':
            from native_356_contract import windows_unicode_evidence
            report['windows_unicode_paths'] = windows_unicode_evidence(source.parent / 'unicode-evidence')
            report['windows_stl_modes'] = windows_stl
    if parity:
        runtime_numpy = installed['numpy']
        if not re.fullmatch(r'[0-9][0-9A-Za-z.+!-]*', runtime_numpy):
            raise ValueError('Invalid NumPy version from the import-verified stock runtime')
        report['numpy_abi'] = {'build': build_numpy, 'runtime': runtime_numpy}
        print(f'OpenVSP parity NumPy: CMake build {build_numpy}; stock runtime {runtime_numpy}')
    (output / 'verification.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Native checks passed for {archive_name}; SHA-256 {report["sha256"]}; GUI review remains pending')


if __name__ == '__main__':
    main()
