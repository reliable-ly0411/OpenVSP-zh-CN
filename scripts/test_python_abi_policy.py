"""OpenVSP 3.57.1 retains the official Python dependency declarations."""
import hashlib
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

# Git blob identities in official OpenVSP_3.57.1 (db456f703b28). The
# 3.57.1 localized line intentionally keeps these upstream files as-is.
OFFICIAL_PYTHON_BLOBS = {
    'CMakeLists.txt': 'b9740a67ca7d51cef876a94349ae0ecb6c760904',
    'packages/requirements.txt': '2572555874f9fb1aeb913cc08997a3f2e5b5d065',
    'packages/environment.yml.in': '8eeff595682ada8ea6e2c2361967850f00311c82',
    'packages/AvlPy/setup.py': '042b662649049d7f4c6e22f54e21eb6d767ebb69',
    'packages/CHARM/setup.py': '055f95109ef19bcb3515ccba151d2ae1234e465e',
    'packages/PyVSP/setup.py': 'fe0d6c15f45a13a38a0bc30f750999412d24bc00',
    'packages/degen_geom/setup.py': '78c417b8001baaa79b7395b829509ce10277da1e',
    'packages/openvsp/conda-recipe/meta.yaml.in': 'c181c7254062a921bd658220839927f44810d64c',
    'packages/openvsp/setup.py.in': '5e9fdf7ed9df47126abd6683f70fd78450e3cd27',
    'packages/openvsp_config/setup.py': 'c00ed6869c37a42acf5c3e11ebca4b25d96c7d2c',
    'packages/pyPMARC/setup.py': 'aa776ab4c5f1c4c2dea2a0701e8ac425dcbd99a2',
    'packages/utilities/setup.py': 'e165a5eb298ca9df080bbc537b27bfb9bd7d05a8',
    'packages/vsp_airfoils/setup.py': 'ec457bfffdc589dc2547100e2fbe437e230af288',
}


class PythonAbiPolicyTests(unittest.TestCase):
    def test_official_python_dependency_sources_are_unchanged(self):
        source = ROOT / 'src/python_api'
        expected_setups = {path for path in OFFICIAL_PYTHON_BLOBS
                           if path.endswith(('/setup.py', '/setup.py.in'))}
        actual_setups = {path.relative_to(source).as_posix()
                         for path in (source / 'packages').glob('*/setup.py*')}
        self.assertEqual(actual_setups, expected_setups)
        for path, expected in OFFICIAL_PYTHON_BLOBS.items():
            with self.subTest(path=path):
                data = (source / path).read_bytes().replace(b'\r\n', b'\n')
                blob = b'blob ' + str(len(data)).encode('ascii') + b'\0' + data
                self.assertEqual(hashlib.sha1(blob).hexdigest(), expected)

    def test_custom_smoke_covers_every_bundled_component(self):
        smoke = (ROOT / 'scripts/localization_resources_smoke.as').read_text()
        for source in (ROOT / 'examples/CustomScripts').glob('*.vsppart'):
            self.assertIn('"' + source.stem + '"', smoke)


if __name__ == '__main__':
    unittest.main()
