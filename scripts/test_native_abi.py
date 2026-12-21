"""只用配置日志和文本样本核验原生构建入口，不安装依赖或加载产品扩展。"""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from native_abi import build_numpy, check_numpy_pin
from native_verify import check_packaged_requirements


class NativeAbiTests(unittest.TestCase):
    def test_cmake_output_and_pre_package_cli(self):
        with tempfile.TemporaryDirectory() as temp, \
                patch.dict(os.environ, GITHUB_WORKSPACE=temp, BACKFILL_VERSION='3.56.0'):
            log = Path(temp) / 'native-configure.log'
            command = [sys.executable, '-B', str(Path(__file__).with_name('native_abi.py'))]
            self.assertIsNone(build_numpy('3.55.0'))
            with self.assertRaises(FileNotFoundError):
                build_numpy('3.56.0')
            line = b'--   Numpy version: 1.26.4\r\n'
            log.write_bytes(b'-- Configure\r\n' + line)
            for version in ('3.56.0', '3.57.0', '3.57.1'):
                self.assertEqual(build_numpy(version), '1.26.4')
            subprocess.run(command, check=True)
            for data in (b'', line * 2, b'--   Numpy version: 1.26.5\n',
                         b'--   Numpy version: 2.0.0\n', b'numpy==1.26.4\n'):
                with self.subTest(data=data):
                    log.write_bytes(data)
                    result = subprocess.run(command, capture_output=True)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(b'CMake must report NumPy', result.stderr)

    def test_both_platform_scripts_gate_packaging_after_configuration(self):
        for name in ('backfill_build.sh', 'native_build_windows.ps1'):
            script = Path(__file__).with_name(name).read_text(encoding='utf-8')
            start = script.index('cmake -S src ')
            end = script.index('cmake --build build --target package', start)
            gate = script[start:end]
            self.assertLess(gate.index('native-configure.log'), gate.index('native_abi.py'))
            if name.endswith('.sh'):
                self.assertIn('set -euo pipefail', script[:start])
            else:
                self.assertIn("if ($LASTEXITCODE -ne 0) { throw 'CMake NumPy ABI check failed' }", gate)

    def test_active_pin_and_byte_identical_checkout(self):
        for bad in (b'# numpy==1.26.4', b'numpy==1.26.40', b'numpy==1.26.4\nNumPy>=2',
                    b'numpy==1.26.4\nnumpy==1.26.4'):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, 'NumPy'):
                check_numpy_pin(bad, 'requirements.txt')
        with tempfile.TemporaryDirectory() as temp:
            root, source = Path(temp) / 'stage', Path(temp) / 'source'
            packages = source / 'src/python_api/packages'
            packages.mkdir(parents=True)
            (root / 'python').mkdir(parents=True)
            for name in ('requirements.txt', 'requirements-dev.txt'):
                for folder in (packages, root / 'python'):
                    (folder / name).write_bytes(b'# ABI\r\nnumpy==1.26.4\r\n')
            check_packaged_requirements(root, source)
            (root / 'python/requirements-dev.txt').write_bytes(b'numpy==1.26.4\r\nother\r\n')
            with self.assertRaisesRegex(ValueError, 'differs from source'):
                check_packaged_requirements(root, source)
