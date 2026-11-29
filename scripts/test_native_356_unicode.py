"""Keep the 3.56 path repair bound to the exact product and real Windows probes."""
from pathlib import Path
import unittest
import json
import tempfile
from unittest.mock import patch
from native_356_windows import STL_CASES, MARKERS, verify_stl_modes
from native_356_contract import OFFICIAL_BASELINE, windows_unicode_evidence, validate_report_policy
import test_native_356_contract as contract_tests
ROOT = Path(__file__).resolve().parents[1]

class Native356UnicodeTests(unittest.TestCase):
    def test_crt_uses_product_and_official_baseline_before_full_build(self):
        script=(ROOT/'scripts/native_build_windows.ps1').read_text()
        self.assertIn('-DUNICODE_SOURCE_ROOT=O:/source', script)
        self.assertIn('-DPATTERN_BASELINE=ca4958f2cf98d5e787a2a3fa37efb497e4903902', script)
        self.assertIn('--source-baseline ca4958f2cf98d5e787a2a3fa37efb497e4903902', script)
        self.assertLess(script.index('unicode_path_tests'),script.index('cmake -S Libraries'))
        self.assertIn("throw 'Exact Windows CRT path regression failed'",script)
        self.assertIn("throw 'Exact Windows directory-pattern regression failed'",script)
        self.assertIn('native_verify.py O:',script)

    def test_harness_selects_actual_header_and_source(self):
        cmake=(ROOT/'scripts/unicode_path_tests/CMakeLists.txt').read_text()
        self.assertIn('UNICODE_SOURCE_ROOT',cmake)
        self.assertIn('PRIVATE "${UNICODE_SOURCE_ROOT}/src/util"',cmake)
        self.assertIn('file(READ "${UNICODE_SOURCE_ROOT}/src/util/FileUtil.cpp"',cmake)
        self.assertIn('WORKING_DIRECTORY "${UNICODE_SOURCE_ROOT}"',cmake)
        self.assertIn('PATTERN_BASELINE 1d6b0b6078716db5854ff04a92610aa58956a0c6 CACHE STRING',cmake)

    def test_reports_preserved_separately_even_after_failure(self):
        workflow=(ROOT/'.github/workflows/native-prerelease.yml').read_text()
        self.assertIn("if: always() && runner.os == 'Windows' && hashFiles('unicode-evidence/*.json') != ''",workflow)
        self.assertIn('name: native-unicode-${{ matrix.platform }}',workflow)
        self.assertIn('path: unicode-evidence/*.json',workflow)

    def test_real_evidence_is_hash_bound_and_wrong_baseline_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)
            crt=dict(kind='crt-path-comparison',passed=True,cases=[{}]*16,failed_cases=[],environment=dict(platform='Windows'))
            patterns=dict(kind='native-file-pattern-comparison',passed=True,cases=[{}]*10,
                source_baseline=OFFICIAL_BASELINE,baseline_exception_reproduced=True,environment=dict(platform='Windows',acp=1252))
            (p/'crt.json').write_text(json.dumps(crt));(p/'patterns.json').write_text(json.dumps(patterns))
            record=windows_unicode_evidence(p)
            self.assertEqual(len(record['crt_sha256']),64)
            self.assertEqual(len(record['patterns_sha256']),64)
            report=contract_tests.Native356ContractTests().report();report['platform']='win64'
            with self.assertRaises(ValueError): validate_report_policy(report)
            report['windows_unicode_paths']=record
            with self.assertRaises(ValueError): validate_report_policy(report)
            report['windows_stl_modes']={mode:dict(filename=name,unicode_filename=True,format='ascii',triangles=1,
                finite_coordinates=True,nondegenerate_geometry=True,sha256='a'*64,bytes=200,
                solids=1 if mode=='standard' else 2) for mode,name in STL_CASES.items()}
            validate_report_policy(report)
            patterns['source_baseline']='f'*40;(p/'patterns.json').write_text(json.dumps(patterns))
            with self.assertRaises(ValueError): windows_unicode_evidence(p)
            patterns['source_baseline']=OFFICIAL_BASELINE;(p/'patterns.json').write_text(json.dumps(patterns))
            crt['passed']=False;(p/'crt.json').write_text(json.dumps(crt))
            with self.assertRaises(ValueError): windows_unicode_evidence(p)

    def test_both_actual_stl_outputs_are_read_and_wrong_mode_is_rejected(self):
        triangle='solid p\nfacet normal 0 0 1\nouter loop\nvertex 0 0 0\nvertex 1 0 0\nvertex 0 1 0\nendloop\nendfacet\nendsolid p\n'
        def fixture(*args, cwd, env):
            for mode,name in STL_CASES.items():
                (cwd/name).write_text(triangle*(1 if mode=='standard' else 2))
            return '\n'.join(MARKERS)
        with tempfile.TemporaryDirectory() as temp, patch('native_356_windows.run', side_effect=fixture):
            records=verify_stl_modes(Path('vspscript.exe'),Path('native_356_stl_smoke.as'),Path(temp),{})
            self.assertEqual(set(records),{'standard','multi-solid'})
            self.assertEqual(records['multi-solid']['solids'],2)
            with self.assertRaises(FileExistsError):
                verify_stl_modes(Path('vspscript.exe'),Path('native_356_stl_smoke.as'),Path(temp),{})
        def wrong_mode(*args, cwd, env):
            fixture(*args,cwd=cwd,env=env)
            (cwd/STL_CASES['multi-solid']).write_text(triangle)
            return '\n'.join(MARKERS)
        with tempfile.TemporaryDirectory() as temp, patch('native_356_windows.run', side_effect=wrong_mode):
            with self.assertRaises(ValueError):
                verify_stl_modes(Path('vspscript.exe'),Path('native_356_stl_smoke.as'),Path(temp),{})
        with tempfile.TemporaryDirectory() as temp, patch('native_356_windows.run', return_value='\n'.join(MARKERS)):
            with self.assertRaises(ValueError):
                verify_stl_modes(Path('vspscript.exe'),Path('native_356_stl_smoke.as'),Path(temp),{})

    def test_actual_output_gate_has_not_been_replaced_by_script_marker(self):
        source=(ROOT/'scripts/native_functional.py').read_text()
        self.assertIn('stl-file-missing',source)
        self.assertIn('validate_stl',source)
        verify=(ROOT/'scripts/native_verify.py').read_text()
        self.assertIn('verify_functional_outputs',verify)
        self.assertIn('windows_git_bytes=stock_native',verify)
        self.assertLess(verify.index("evidence_dir / 'stl-modes.json'"),verify.index('source_files = verify_package'))

if __name__ == '__main__': unittest.main()
