"""Sealed native source contract for the 3.56.0 rc.41 five-platform candidate."""
import hashlib
import json
import shutil
import os
from pathlib import Path
import platform
import re
import sys

PROFILE = "official-3.56.0-rc41"
SOURCE_SHA = "1bdee8d612f790f82fe41f8326fad1f79b3856ef"
VERSION = "3.56.0"
REQUIREMENTS_BLOB = "2572555874f9fb1aeb913cc08997a3f2e5b5d065"
SOURCE_BLOBS = {
    "src/python_api/packages/requirements.txt": REQUIREMENTS_BLOB,
    "src/geom_core/Vehicle.cpp": "349bdfd2cdfe7b6b7dc173a7933d669f8d636c0b",
    "src/util/FileUtil.cpp": "c307c1b90bf29b15d53deb1dcbc249574c4a559a",
    "src/util/FileUtil.h": "bf8730e2c870ae5b0d4c0e3974da222bb56a5ebd",
    "src/vsp/CMakeLists.txt": "1cad6c9de584d302eb6c23a0240ba879c61e20d2",
    "src/xmlvsp/XmlUtil.cpp": "177fd1c529e7db03f780feb07738d5629d24576d",
    "src/geom_core/ParmContainer.cpp": "ad6185ca511594593d1281caf74f88ee353488e9",
}
OFFICIAL_BASELINE = "ca4958f2cf98d5e787a2a3fa37efb497e4903902"
XML_LIMIT = "not exercised; official upstream code retained"
TARGETS = {
    "Ubuntu-24.04_amd64": ("x86_64", "Linux", "x86_64"),
    "Ubuntu-24.04_arm64-Python3.12": ("aarch64", "Linux", "aarch64"),
    "win64": ("x86_64", "Windows", "AMD64"),
    "macOS-15-arm64-Python3.11": ("arm64", "Darwin", "arm64"),
    "macOS-15-x86_64-Python3.11": ("x86_64", "Darwin", "x86_64"),
}


def requested(profile, sha, version, target, arch, system, machine, os_release=None, mac_version=""):
    if not profile:
        return False
    if (profile, sha, version) != (PROFILE, SOURCE_SHA, VERSION):
        raise ValueError("Native stock contract requires the exact reviewed 3.56 rc.41 source")
    if target not in TARGETS or (arch, system, machine) != TARGETS[target]:
        raise ValueError("Native stock platform or actual host architecture does not match")
    if system == "Linux" and (os_release or {}).get("ID") != "ubuntu":
        raise ValueError("Native stock Linux target requires Ubuntu")
    if system == "Linux" and (os_release or {}).get("VERSION_ID") != "24.04":
        raise ValueError("Native stock Linux target requires Ubuntu 24.04")
    if system == "Darwin" and mac_version.split(".")[0] != "15":
        raise ValueError("Native stock macOS target requires the actual macOS 15 host")
    return True


def verify_source(source):
    for name, expected in SOURCE_BLOBS.items():
        data = (Path(source) / name).read_bytes()
        actual = hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()
        if actual != expected:
            raise ValueError("Official 3.56 source contract changed: " + name)
    if (Path(source) / "src/vsp/vsp.rc.in").exists():
        raise ValueError("Stock 3.56 source must not add a downstream Windows resource")


def environment_requested(source):
    system = platform.system()
    result = requested(os.environ.get("OPENVSP_NATIVE_SOURCE_PROFILE"),
                       os.environ["BACKFILL_SHA"], os.environ["BACKFILL_VERSION"],
                       os.environ["BACKFILL_PLATFORM"], os.environ["BACKFILL_ARCH"],
                       system, platform.machine(),
                       platform.freedesktop_os_release() if system == "Linux" else {},
                       platform.mac_ver()[0])
    if result:
        verify_source(source)
    return result


def preserve_static_openmp_notices(root, formula_prefix, notices):
    """Static OpenMP is not visible in the dylib closure, but still needs notices."""
    root, prefix = Path(root), Path(formula_prefix).resolve()
    if not (prefix / "INSTALL_RECEIPT.json").is_file():
        raise ValueError("Static OpenMP needs its installed Homebrew formula receipt")
    found = []
    for source in prefix.rglob("*"):
        if source.is_file() and source.name.upper().startswith(("LICENSE", "COPYING", "NOTICE", "COPYRIGHT")):
            relative = source.relative_to(prefix)
            target = root / "third-party-licenses/libomp" / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            found.append(relative.as_posix())
    if not found:
        raise ValueError("Static OpenMP license/notice files are missing")
    notices["libomp"] = dict(license_files=sorted(found),
        formula="https://formulae.brew.sh/formula/libomp", linkage="static OpenMP")
    (root / "third-party-dependencies.json").write_text(json.dumps(notices, indent=2) + "\n")


def windows_unicode_evidence(directory):
    directory = Path(directory)
    crt_file, patterns_file = directory / 'crt.json', directory / 'patterns.json'
    crt, patterns = json.loads(crt_file.read_text()), json.loads(patterns_file.read_text())
    if (crt.get('kind') != 'crt-path-comparison' or crt.get('passed') is not True
            or len(crt.get('cases', [])) != 16 or crt.get('failed_cases') != []
            or crt.get('environment', {}).get('platform') != 'Windows'):
        raise ValueError('Real Windows CRT evidence is missing or failed')
    if (patterns.get('kind') != 'native-file-pattern-comparison' or patterns.get('passed') is not True
            or patterns.get('source_baseline') != OFFICIAL_BASELINE
            or len(patterns.get('cases', [])) != 10
            or patterns.get('baseline_exception_reproduced') is not True
            or patterns.get('environment', {}).get('platform') != 'Windows'
            or patterns['environment'].get('acp') != 1252):
        raise ValueError('Real official-baseline Windows filename comparison is missing or failed')
    return dict(baseline=OFFICIAL_BASELINE, crt_cases=16, pattern_cases=10,
        crt_sha256=hashlib.sha256(crt_file.read_bytes()).hexdigest(),
        patterns_sha256=hashlib.sha256(patterns_file.read_bytes()).hexdigest(),
        baseline_exception_reproduced=True)


def policy_record():
    return dict(profile=PROFILE, requirements_git_blob=REQUIREMENTS_BLOB,
                source_blobs=SOURCE_BLOBS, xml_entity_cases=XML_LIMIT)


def validate_report_policy(report):
    if report.get("source_sha") != SOURCE_SHA:
        raise ValueError("Stock report is not the sealed source")
    if report.get("source_policy") != policy_record():
        raise ValueError("Missing exact official requirements and boundary policy")
    installed, abi = report.get("requirements_install", {}), report.get("numpy_abi", {})
    if set(abi) != {"build", "runtime"} or not all(
            isinstance(v, str) and re.fullmatch(r"[0-9][0-9A-Za-z.+!-]*", v) for v in abi.values()):
        raise ValueError("Missing actual build/runtime NumPy ABI evidence")
    if (installed.get("numpy") != abi["runtime"] or installed.get("pip_check") != "passed"
            or VERSION not in installed.get("version", "") or not installed.get("extensions")):
        raise ValueError("Stock requirements were not imported and checked in a fresh environment")
    boundary = report.get("filesystem_boundary", {})
    if (boundary.get("xml_entity_cases") != XML_LIMIT or boundary.get("unicode_filename") != "verified"
            or boundary.get("persisted_names") != 14 or boundary.get("xml") != "verified"):
        raise ValueError("Stock boundary coverage and explicit XML limitation must be recorded")
    if report.get('platform') == 'win64':
        evidence = report.get('windows_unicode_paths', {})
        if (evidence.get('baseline') != OFFICIAL_BASELINE or evidence.get('crt_cases') != 16
                or evidence.get('pattern_cases') != 10 or evidence.get('baseline_exception_reproduced') is not True
                or any(not re.fullmatch('[0-9a-f]{64}', evidence.get(k, ''))
                       for k in ('crt_sha256', 'patterns_sha256'))):
            raise ValueError('Windows report lacks hash-bound real UTF-8 path regressions')
        from native_356_windows import STL_CASES
        modes = report.get('windows_stl_modes', {})
        if set(modes) != set(STL_CASES):
            raise ValueError('Both real Windows STL writer outputs must be verified')
        for mode, filename in STL_CASES.items():
            case = modes[mode]
            if (case.get('filename') != filename or case.get('unicode_filename') is not True
                    or case.get('format') != 'ascii' or not isinstance(case.get('triangles'), int)
                    or case['triangles'] < 1 or case.get('finite_coordinates') is not True
                    or case.get('nondegenerate_geometry') is not True
                    or not re.fullmatch('[0-9a-f]{64}', case.get('sha256', ''))
                    or not isinstance(case.get('bytes'), int) or case['bytes'] < 1
                    or not isinstance(case.get('solids'), int)
                    or (case['solids'] != 1 if mode == 'standard' else case['solids'] < 2)):
                raise ValueError('Windows STL mode or exact UTF-8 output was not verified')

    if report.get("source_worktree_clean") is not True:
        raise ValueError("Stock source worktree was not verified clean")


if __name__ == "__main__":
    if len(sys.argv) != 2 or not environment_requested(Path(sys.argv[1])):
        raise SystemExit("An explicit sealed native source profile is required")
    print("Exact official 3.56 native source/platform contract verified")
