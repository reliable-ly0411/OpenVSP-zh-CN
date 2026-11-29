"""Offline positive and negative checks for the sealed 3.56 native release policy."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from native_356_contract import (PROFILE, SOURCE_SHA, VERSION, TARGETS, SOURCE_BLOBS,
    XML_LIMIT, requested, verify_source, policy_record, validate_report_policy, preserve_static_openmp_notices)

class Native356ContractTests(unittest.TestCase):
    def request(self, target="Ubuntu-24.04_amd64", **kw):
        arch, system, machine = TARGETS.get(target, TARGETS['Ubuntu-24.04_amd64'])
        args = dict(profile=PROFILE, sha=SOURCE_SHA, version=VERSION, target=target,
                    arch=arch, system=system, machine=machine,
                    os_release={"ID":"ubuntu","VERSION_ID":"24.04"}, mac_version="15.7.2")
        args.update(kw)
        return requested(**args)

    def test_all_five_actual_hosts(self):
        for target in TARGETS:
            with self.subTest(target=target):
                self.assertTrue(self.request(target))

    def test_profile_cannot_enable_another_source_or_platform(self):
        for wrong in [
            {"sha":"a"*40}, {"version":"3.55.0"}, {"profile":"arbitrary"},
            {"target":"ubuntu-latest"}, {"arch":"universal"}, {"machine":"other"},
            {"system":"Darwin"}, {"os_release":{"ID":"debian","VERSION_ID":"24.04"}},
            {"os_release":{"ID":"ubuntu","VERSION_ID":"22.04"}},
        ]:
            with self.subTest(wrong=wrong), self.assertRaises(ValueError):
                self.request(**wrong)

    def test_mac14_is_not_mac15_and_x64_cannot_masquerade_as_arm(self):
        for kw in [{"mac_version":"14.7"},{"machine":"x86_64"},{"arch":"x86_64"}]:
            with self.subTest(kw=kw), self.assertRaises(ValueError):
                self.request("macOS-15-arm64-Python3.11",**kw)

    def test_historical_release_has_no_profile(self):
        for profile in [None,""]:
            self.assertFalse(self.request(profile=profile,sha="a"*40,version="3.55.0"))

    def test_source_bytes_and_absent_downstream_resource(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            for path in SOURCE_BLOBS:
                p=root/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b"fixture")
            with self.assertRaises(ValueError):
                verify_source(root)
            with patch("native_356_contract.hashlib.sha1") as digest:
                digest.return_value.hexdigest.side_effect=list(SOURCE_BLOBS.values())
                verify_source(root)
                (root/"src/vsp/vsp.rc.in").touch()
                digest.return_value.hexdigest.side_effect=list(SOURCE_BLOBS.values())
                with self.assertRaises(ValueError):
                    verify_source(root)

    def test_static_openmp_notice_is_packaged_without_a_dylib(self):
        with tempfile.TemporaryDirectory() as temp:
            base=Path(temp); prefix=base/"libomp"; root=base/"package"
            prefix.mkdir();root.mkdir()
            (prefix/"INSTALL_RECEIPT.json").write_text("{}")
            with self.assertRaises(ValueError):
                preserve_static_openmp_notices(root,prefix,{})
            (prefix/"LICENSE.TXT").write_text("upstream LLVM license")
            notices={}
            preserve_static_openmp_notices(root,prefix,notices)
            self.assertEqual((root/"third-party-licenses/libomp/LICENSE.TXT").read_text(),"upstream LLVM license")
            self.assertEqual(notices["libomp"]["linkage"],"static OpenMP")
            self.assertNotIn(str(prefix),(root/"third-party-dependencies.json").read_text())
            self.assertEqual(json.loads((root/"third-party-dependencies.json").read_text()),notices)

    def report(self):
        return dict(source_sha=SOURCE_SHA, source_policy=policy_record(), source_worktree_clean=True,
            numpy_abi={"build":"2.3.5","runtime":"2.3.5"},
            requirements_install={"numpy":"2.3.5","version":"OpenVSP 3.56.0",
                                  "pip_check":"passed","extensions":["_vsp.so"]},
            filesystem_boundary={"unicode_filename":"verified","persisted_names":14,
                                 "xml":"verified","xml_entity_cases":XML_LIMIT})

    def test_import_verified_stock_numpy_is_not_replaced_with_legacy_pin(self):
        validate_report_policy(self.report())

    def test_rejects_missing_or_forged_abi_and_boundary_evidence(self):
        changes=[
            ("source_sha","b"*40),("source_policy",{}),("numpy_abi",{}),
            ("numpy_abi",{"build":"2.3.5","runtime":"invalid/path"}),
            ("requirements_install",{"numpy":"2.3.5","pip_check":"passed"}),
            ("requirements_install",dict(self.report()["requirements_install"],numpy="1.26.4")),
            ("filesystem_boundary",dict(self.report()["filesystem_boundary"],xml_entity_cases="all verified")),
            ("filesystem_boundary",dict(self.report()["filesystem_boundary"],persisted_names=12)),
            ("source_worktree_clean",False),
        ]
        for key,value in changes:
            report=self.report();report[key]=value
            with self.subTest(key=key,value=value),self.assertRaises(ValueError):
                validate_report_policy(report)

    def test_release_notes_keep_version_specific_constraints(self):
        from native_release import release_body
        body=release_body("3.56.0-zh-CN.rc.41",SOURCE_SHA,"example/repo")
        self.assertIn("两项含 XML 实体",body)
        self.assertIn("LLVM18",body)
        self.assertIn("五个有 CC0",body)
        self.assertNotIn("八个整机示例全部保留",body)
        self.assertNotIn("依赖约束 <2",body)
        self.assertNotIn("\\n",body.split("<details>")[0])
        historical=release_body("3.55.0-zh-CN.rc.3","a"*40,"example/repo")
        self.assertIn("NumPy 1.26.4",historical)
        self.assertIn("八个整机示例全部保留",historical)

if __name__ == "__main__":
    unittest.main()
