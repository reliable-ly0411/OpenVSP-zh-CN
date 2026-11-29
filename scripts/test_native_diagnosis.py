"""Keep targeted build diagnosis separate from five-platform publication."""
from pathlib import Path
import subprocess
import unittest
from native_plan import diagnostic_matrix, platforms_for
from native_promote import validate_jobs

class NativeDiagnosisTests(unittest.TestCase):
    def test_default_still_requires_all_five_platforms(self):
        self.assertEqual(len(diagnostic_matrix("a"*40,"3.56.0-zh-CN.rc.41")["include"]),5)

    def test_targeted_build_uses_only_a_known_native_target(self):
        for p in platforms_for("3.56.0"):
            rows=diagnostic_matrix("a"*40,"3.56.0-zh-CN.rc.41",p["platform"])["include"]
            self.assertEqual(len(rows),1)
            self.assertEqual(rows[0]["platform"],p["platform"])
        for wrong in ["macos-15","macOS-14-arm64-Python3.11","all; injected"]:
            with self.assertRaises(ValueError):
                diagnostic_matrix("a"*40,"3.56.0-zh-CN.rc.41",wrong)

    def test_diagnostic_success_cannot_pass_original_promotion_job_gate(self):
        jobs=[{"name":n,"status":"completed","conclusion":"success"} for n in
              ("regression","plan","3.56.0 / macOS-15-arm64-Python3.11")]
        with self.assertRaises(ValueError):
            validate_jobs(jobs,"3.56.0")

    def test_workflow_keeps_assembly_off_for_diagnostics_and_full_build_lock(self):
        text=(Path(__file__).parents[1]/".github/workflows/native-prerelease.yml").read_text()
        self.assertIn("  assemble:\n    if: inputs.diagnostic_platform == ''",text)
        self.assertIn("group: native-prerelease-${{ inputs.new_tag || github.ref }}",text)
        self.assertIn("-diagnostic-{0}",text)

    def test_presence_check_works_for_unset_empty_and_nonempty_in_posix_shell(self):
        code='unset OPENVSP_QA_PARITY_PROFILE; test -z "${OPENVSP_QA_PARITY_PROFILE+x}"; OPENVSP_QA_PARITY_PROFILE=; test -n "${OPENVSP_QA_PARITY_PROFILE+x}"; OPENVSP_QA_PARITY_PROFILE=valid; test -n "${OPENVSP_QA_PARITY_PROFILE+x}"'
        subprocess.run(["sh","-ec",code],check=True)
        text=(Path(__file__).parents[1]/"scripts/backfill_build.sh").read_text()
        self.assertNotIn("-v OPENVSP_QA_PARITY_PROFILE",text)
        self.assertIn('${OPENVSP_QA_PARITY_PROFILE+x}',text)

if __name__ == "__main__":
    unittest.main()
