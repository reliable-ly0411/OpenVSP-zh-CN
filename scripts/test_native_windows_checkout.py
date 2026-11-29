"""Windows checkouts must preserve the source blob bytes used by release guards."""
from pathlib import Path
import os
import subprocess
import tempfile
import unittest

class NativeWindowsCheckoutTests(unittest.TestCase):
    def test_workflow_disables_conversion_before_the_first_build_checkout(self):
        text=(Path(__file__).parents[1]/".github/workflows/native-prerelease.yml").read_text()
        build=text.split("\n  build:",1)[1].split("\n  assemble:",1)[0]
        setup=build.index("- name: Preserve exact source bytes on Windows")
        checkout=build.index("- name: Checkout exact workflow tooling")
        self.assertLess(setup,checkout)
        pre=build[setup:checkout]
        self.assertIn("if: runner.os == 'Windows'",pre)
        self.assertIn("git config --global core.autocrlf false",pre)
        self.assertIn("git config --global core.eol lf",pre)

    def test_git_autocrlf_reproduces_hash_mismatch_and_false_preserves_bytes(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            def git(*args):
                return subprocess.run(["git","-C",str(root),*args],check=True,capture_output=True).stdout
            git("init")
            git("config","core.autocrlf","false")
            (root/".gitattributes").write_bytes(b"* text=auto\n")
            expected=b"CMAKE_MINIMUM_REQUIRED(VERSION 3.24)\nadd_executable(vsp)\n"
            path=root/"CMakeLists.txt";path.write_bytes(expected)
            git("add",".")
            git("config","core.autocrlf","true")
            path.unlink();git("checkout-index","--force","--all")
            self.assertEqual(path.read_bytes(),expected.replace(b"\n",b"\r\n"))
            git("config","core.autocrlf","false")
            git("config","core.eol","lf")
            path.unlink();git("checkout-index","--force","--all")
            self.assertEqual(path.read_bytes(),expected)

if __name__ == "__main__":
    unittest.main()
