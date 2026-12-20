"""Offline checks for the packaged Python dependency/build ABI contract."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
PACKAGES = ROOT / 'src/python_api/packages'


class PythonAbiPolicyTests(unittest.TestCase):
    def test_requirement_and_conda_environment_pin_build_numpy(self):
        for name in ('requirements.txt', 'requirements-dev.txt'):
            with self.subTest(name=name):
                self.assertIn('numpy==1.26.4', (PACKAGES / name).read_text(encoding='utf-8').splitlines())
        env = (PACKAGES / 'environment.yml.in').read_text().splitlines()
        self.assertIn('  - numpy=1.26.4', env)
        self.assertIn('  - python=@Python3_VERSION_MAJOR@.@Python3_VERSION_MINOR@', env)

    def test_conda_recipe_matches_compiled_extension(self):
        # 扩展已由 CMake 编译，Conda 构建与安装时都要匹配同一个 Python 次版本。
        recipe = (PACKAGES / 'openvsp/conda-recipe/meta.yaml.in').read_text().splitlines()
        self.assertEqual(recipe.count('    - python @Python3_VERSION_MAJOR@.@Python3_VERSION_MINOR@.*'), 2)
        self.assertIn('    - numpy >=1.26.4,<2', recipe)

    def test_manifest_includes_macos_runtime_and_notices(self):
        # native_verify.py 将 macOS 依赖及许可放在模块内，需随安装包一同搬移。
        manifest = (PACKAGES / 'openvsp/MANIFEST.in').read_text().splitlines()
        self.assertIn('graft openvsp/lib', manifest)
        self.assertIn('graft openvsp/third-party-licenses', manifest)
        self.assertIn('include openvsp/third-party-dependencies.json', manifest)

    def test_each_package_numpy_requirement_has_abi_ceiling(self):
        declarations = list(PACKAGES.glob('*/setup.py')) + [PACKAGES / 'openvsp/setup.py.in']
        for path in declarations:
            for requirement in re.findall(r'''["'](numpy[^"']*)["']''', path.read_text()):
                with self.subTest(package=path.parent.name):
                    self.assertEqual(requirement, 'numpy>=1.26.4,<2')

    def test_custom_smoke_covers_every_bundled_component(self):
        smoke = (ROOT / 'scripts/localization_resources_smoke.as').read_text()
        for source in (ROOT / 'examples/CustomScripts').glob('*.vsppart'):
            self.assertIn('"' + source.stem + '"', smoke)


if __name__ == '__main__':
    unittest.main()
