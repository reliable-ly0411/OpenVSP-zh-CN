"""Exact output checks for both packaged Windows STL writers; never trust markers alone."""
import hashlib
from pathlib import Path
from backfill_verify import run
from native_functional import read_output, validate_stl

STL_CASES = {'standard': '目录 100%/普通 中文.stl',
             'multi-solid': '目录 100%/多实体 中文.stl'}
MARKERS = {'NATIVE_356_STANDARD_STL_PASS', 'NATIVE_356_MULTISOLID_STL_PASS'}


def verify_stl_modes(executable, script, scratch, env):
    if script.name != 'native_356_stl_smoke.as':
        raise ValueError('Wrong Windows 3.56 STL fixture')
    directory = Path(scratch) / 'windows-stl-modes'
    directory.mkdir()  # Must not accept outputs from a prior attempt.
    (directory / '目录 100%').mkdir()
    output = run(executable, '-script', script, cwd=directory, env=env)
    if 'FAIL' in output or not MARKERS.issubset({line.strip() for line in output.splitlines()}):
        raise ValueError('Packaged Windows STL mode script failed')
    records = {}
    for mode, name in STL_CASES.items():
        data = read_output(directory, name, 'stl', 8 * 1024 * 1024)
        validation = validate_stl(data)
        solids = sum(line.split()[:1] == ['solid'] for line in data.decode('utf-8').splitlines())
        if validation['format'] != 'ascii' or (solids != 1 if mode == 'standard' else solids < 2):
            raise ValueError('STL output did not preserve the requested solid mode')
        records[mode] = dict(validation, filename=name, solids=solids,
                             sha256=hashlib.sha256(data).hexdigest(), bytes=len(data))
    actual = {p.relative_to(directory).as_posix() for p in directory.rglob('*.stl')}
    if actual != set(STL_CASES.values()):
        raise ValueError('Unexpected or incorrectly encoded Windows STL filename')
    return records
