"""Guard each reviewed stock resource by its exact Git blob, not an OS bypass."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from check_localization_release import ROOT, STOCK_WINDOW_RESOURCE_BLOBS, check_stock_window_resources, read_version


class StockResourceTests(unittest.TestCase):
    def check_fixture(self, root, version, would_hash_as):
        with patch("check_localization_release.hashlib.sha1") as sha:
            sha.return_value.hexdigest.return_value = would_hash_as
            check_stock_window_resources(root, version)

    def test_reviewed_target_and_no_downstream_resource_for_each_version(self):
        expected = {
            "3.56.0": "1cad6c9de584d302eb6c23a0240ba879c61e20d2",
            "3.57.0": "5947fa110b763a439a824217b1ce455736917589",
            "3.57.1": "5947fa110b763a439a824217b1ce455736917589",
        }
        self.assertEqual(STOCK_WINDOW_RESOURCE_BLOBS, expected)
        for version, expected_hash in expected.items():
            with self.subTest(version=version), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                (root / "src/vsp").mkdir(parents=True)
                (root / "src/vsp/CMakeLists.txt").write_bytes(b"fixture")
                self.check_fixture(root, version, expected_hash)
                (root / "src/vsp/vsp.rc.in").touch()
                with self.assertRaisesRegex(SystemExit, "不应包含下游"):
                    self.check_fixture(root, version, expected_hash)

    def test_356_target_cannot_impersonate_3571(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "src/vsp").mkdir(parents=True)
            (root / "src/vsp/CMakeLists.txt").write_bytes(b"old version")
            with self.assertRaisesRegex(SystemExit, "3.57.1 原版窗口资源校验失败"):
                self.check_fixture(root, "3.57.1", STOCK_WINDOW_RESOURCE_BLOBS["3.56.0"])

    def test_checked_out_source_matches_the_official_blob(self):
        check_stock_window_resources(ROOT, read_version())


if __name__ == "__main__":
    unittest.main()
