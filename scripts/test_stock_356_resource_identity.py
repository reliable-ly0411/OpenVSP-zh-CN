"""The 3.56 resource guard is an exact upstream contract, not a platform bypass."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from check_localization_release import check_stock_356_resources

class StockResourceTests(unittest.TestCase):
    def test_exact_official_target_and_no_downstream_resource(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); (root / "src/vsp").mkdir(parents=True)
            (root / "src/vsp/CMakeLists.txt").write_bytes(b"fixture")
            with patch("check_localization_release.hashlib.sha1") as sha:
                sha.return_value.hexdigest.return_value = "1cad6c9de584d302eb6c23a0240ba879c61e20d2"
                check_stock_356_resources(root)
                (root / "src/vsp/vsp.rc.in").touch()
                with self.assertRaises(SystemExit):
                    check_stock_356_resources(root)

    def test_unrecognized_cmake_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); (root / "src/vsp").mkdir(parents=True)
            (root / "src/vsp/CMakeLists.txt").write_bytes(b"arbitrary target")
            with self.assertRaises(SystemExit):
                check_stock_356_resources(root)

if __name__ == "__main__":
    unittest.main()
