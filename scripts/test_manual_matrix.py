"""直接运行手动工作流的 Bash 归集段，只使用临时文件，不调用打包器或上传服务。"""
import os
from pathlib import Path
import subprocess
import tempfile
import textwrap
import unittest

WORKFLOW = (Path(__file__).resolve().parents[1] / '.github/workflows/build.yml').read_text(encoding='utf-8')
SHA = 'a' * 40


def bash_step(name):
    # 维护回归使用标准库，避免为读取工作流额外安装 YAML 依赖。
    text = WORKFLOW.split('- name: ' + name + '\n', 1)[1].split('\n      - name:', 1)[0]
    return textwrap.dedent(text.split('run: |\n', 1)[1])


class ManualMatrixTests(unittest.TestCase):
    def test_dispatch_and_diagnostics_only(self):
        self.assertEqual(WORKFLOW.split('\non:\n')[1].split('\npermissions:')[0].strip(), 'workflow_dispatch:')
        self.assertIn('permissions:\n  contents: read', WORKFLOW)
        self.assertIn('persist-credentials: false', WORKFLOW)
        for forbidden in (': write', 'native_', 'gh release', 'help_zip', 'libomp.a', 'continue-on-error'):
            self.assertNotIn(forbidden, WORKFLOW)
        self.assertIn('if-no-files-found: error', WORKFLOW)
        self.assertIn('name: artifact-${{ matrix.os }}-${{ matrix.python-version }}', WORKFLOW)
        self.assertIn('path: ${{ github.workspace }}/artifacts', WORKFLOW)
        self.assertIn("if: matrix.os == 'macos-15' && matrix.python-version == '3.11'", WORKFLOW)
        self.assertIn('cp build/doc/html.zip build/pydoc.zip artifacts/', WORKFLOW)

    def test_compatible_toolchain_and_both_mac_generators(self):
        self.assertIn("python-version: ['3.11', '3.12']", WORKFLOW)
        self.assertIn("if: matrix.os != 'ubuntu-24.04'", WORKFLOW)
        for dep in ('python3-venv', 'libx11-dev', 'libxft-dev', 'libfontconfig1-dev', 'libxrender-dev',
                    'libxinerama-dev', 'libxcursor-dev', 'libxfixes-dev'):
            self.assertIn(dep, WORKFLOW)
        build = bash_step('Build CPack diagnostics')
        for token in ('/usr/bin/python3', 'cmake==3.31.6', 'numpy==1.26.4', '-DPython3_EXECUTABLE=$python_exe',
                      '-DPYTHON_EXECUTABLE=$python_exe', 'generator=DEB', 'generator=ZIP', 'build_package BUNDLE'):
            self.assertIn(token, build)
        self.assertLess(build.index('Numpy version:'), build.index('--target package'))
        subprocess.run(['bash', '-n'], input=build, text=True, check=True)

    def test_configuration_must_succeed_and_find_the_pinned_numpy(self):
        build = bash_step('Build CPack diagnostics')
        # 仅执行生成器选择与失败控制。桩记录到达打包步骤的次数。
        stub = """
            set -euo pipefail
            common=(Release); source_args=(python); generator=ZIP
            cmake() {
                if [[ $1 == -S ]]; then
                    echo "--   Numpy version: $NUMPY"
                    return "$STATUS"
                fi
                echo package >> targets
            }
        """
        for numpy, status, expected in [('1.26.4', 0, 2), ('2.0.0', 0, 0), ('', 0, 0), ('1.26.4', 17, 0)]:
            with self.subTest(numpy=numpy, status=status), tempfile.TemporaryDirectory() as tmp:
                env = dict(os.environ, RUNNER_OS='macOS', NUMPY=numpy, STATUS=str(status))
                result = subprocess.run(['bash', '-c', stub + build[build.index('build_package()'):]],
                                        cwd=tmp, env=env, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0 if expected else status or 1, result.stderr)
                targets = Path(tmp) / 'targets'
                self.assertEqual(targets.read_text().splitlines() if targets.exists() else [], ['package'] * expected)

    def collect(self, runner, files, succeeds=True, python='3.12', arch='X64'):
        with tempfile.TemporaryDirectory(prefix='manual cpack ') as tmp:
            build = Path(tmp) / 'build'
            build.mkdir()
            for name, content in files.items():
                (build / name).write_bytes(content)
            os_id = {'Linux': 'ubuntu-24.04', 'Windows': 'windows-2022',
                     'macOS': 'macos-15-intel' if arch == 'X64' else 'macos-15'}[runner]
            env = dict(os.environ, RUNNER_OS=runner, RUNNER_ARCH=arch, MATRIX_OS=os_id,
                       PYTHON_VERSION=python, GITHUB_SHA=SHA)
            result = subprocess.run(['bash', '-c', bash_step('Collect CPack diagnostics')],
                                    cwd=tmp, env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode == 0, succeeds, result.stderr)
            if succeeds:
                expected = {f'{Path(n).stem}-{os_id}-{arch}-Python{python}_{SHA}{Path(n).suffix}': data
                            for n, data in files.items()}
                actual = {p.name: p.read_bytes() for p in (Path(tmp) / 'artifacts').iterdir()}
                self.assertEqual(actual, expected)
                self.assertEqual({p.name: p.read_bytes() for p in build.iterdir()}, files)

    def test_numeric_and_full_zh_versions_survive_collection(self):
        # DEB 和 BUNDLE 可能只有数字版本，不能从 ZIP 推造版本号。
        for version in ('3.56.0', '3.56.0-zh-CN.rc.43', '3.57.0-zh-CN.rc.2', '3.57.1-zh-CN.rc.2'):
            prefix = 'OpenVSP-' + version
            with self.subTest(version=version):
                for suffix in ('-Linux.deb', '-Linux-x86_64.deb'):
                    self.collect('Linux', {prefix + suffix: b'deb'})
                self.collect('Windows', {prefix + '-win64.zip': b'win'})
                for arch in ('X64', 'ARM64'):
                    self.collect('macOS', {prefix + '-MacOS.zip': b'zip', prefix + '-MacOS.dmg': b'dmg'},
                                 python='3.11', arch=arch)

    def test_missing_empty_ambiguous_and_wrong_platform_stop_before_upload(self):
        mac = 'OpenVSP-3.56.0-zh-CN.rc.43-MacOS.zip'
        dmg = 'OpenVSP-3.56.0-MacOS.dmg'
        for runner, files in (
            ('macOS', {mac: b'zip'}), ('macOS', {dmg: b'dmg'}),
            ('macOS', {mac: b'zip', dmg: b''}),
            ('macOS', {mac: b'zip', dmg: b'dmg', 'OpenVSP-old-MacOS.dmg': b'old'}),
            ('Windows', {mac: b'zip'}), ('Linux', {}),
            ('Linux', {'OpenVSP-1-Linux.deb': b'1', 'OpenVSP-2-Linux.deb': b'2'}),
        ):
            with self.subTest(files=files):
                self.collect(runner, files, succeeds=False)
