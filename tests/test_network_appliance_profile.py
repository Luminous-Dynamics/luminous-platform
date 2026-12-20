"""Adversarial contracts for the network-appliance qualification profile."""
from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.validate_network_appliance_profile import (
    DuplicateJSONKeyError,
    load_json,
    strict_json_loads,
    validate_profile_data,
)


ROOT = Path(__file__).resolve().parents[1]


class NetworkApplianceProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.profile = load_json(ROOT / "profiles/network-appliance-bpi-r4-pro-8x-v1.json")
        cls.profile_schema = load_json(ROOT / "schemas/network-appliance-qualification-profile-v1.schema.json")
        cls.receipt_schema = load_json(ROOT / "schemas/community-hardware-test-receipt-v1.schema.json")

    def validate(self, profile=None):
        return validate_profile_data(
            copy.deepcopy(self.profile if profile is None else profile),
            self.profile_schema,
            self.receipt_schema,
        )

    def test_checked_in_profile_is_valid_and_not_qualified(self) -> None:
        self.assertEqual(self.validate(), [])
        self.assertEqual(self.profile["status"], "draft_not_qualified")
        self.assertEqual(self.profile["subject"]["physical_identity_state"], "vendor_documented_only")

    def test_duplicate_json_keys_are_rejected(self) -> None:
        with self.assertRaises(DuplicateJSONKeyError):
            strict_json_loads('{"state":"draft","state":"qualified"}')

    def test_suite_ids_must_be_unique(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["suites"][1]["suite_id"] = profile["suites"][0]["suite_id"]
        self.assertTrue(any("suite IDs must be unique" in item for item in self.validate(profile)))

    def test_test_ids_must_be_globally_unique(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["suites"][0]["tests"][0]["test_id"] = profile["suites"][0]["tests"][1]["test_id"]
        self.assertTrue(any("test IDs must be globally unique" in item for item in self.validate(profile)))

    def test_profile_and_receipt_ids_must_match(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["receipt_contract"]["required_campaign_profile_id"] = "different-profile"
        self.assertTrue(any("must exactly match profile_id" in item for item in self.validate(profile)))

    def test_physical_boot_and_vlan_tests_cannot_be_downgraded_to_emulation(self) -> None:
        profile = copy.deepcopy(self.profile)
        for suite in profile["suites"]:
            for test in suite["tests"]:
                if test["test_id"] == "switch-tagged-vlan-host-arp":
                    test["execution"] = "emulated"
        self.assertTrue(any("must remain a physical test" in item for item in self.validate(profile)))

    def test_malformed_unhashable_test_id_fails_closed(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["suites"][0]["tests"][0]["test_id"] = {"unexpected": "object"}
        self.assertTrue(any("test ID set differs" in item for item in self.validate(profile)))

    def test_malformed_line_rate_speed_fails_closed(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["line_rate_reference"][0]["link_speed"] = ["10GbE"]
        errors = self.validate(profile)
        self.assertTrue(any("line_rate_reference" in item for item in errors))

    def test_receipt_schema_drift_is_rejected(self) -> None:
        receipt = copy.deepcopy(self.receipt_schema)
        del receipt["$defs"]["subject"]["required"][0]
        errors = validate_profile_data(
            copy.deepcopy(self.profile),
            self.profile_schema,
            receipt,
        )
        self.assertTrue(any("generic receipt $defs.subject" in item for item in errors))

    def test_combo_ports_must_remain_mutually_exclusive(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["subject"]["ports"][0]["shared_resource"] = False
        self.assertTrue(any("10g_combo_pairs" in item for item in self.validate(profile)))

    def test_fpc_is_not_misrepresented_as_rj45(self) -> None:
        profile = copy.deepcopy(self.profile)
        item = next(x for x in profile["subject"]["ports"] if x["port_group"] == "1g_fpc_lan")
        item["notes"] = "1G RJ45 connector."
        self.assertTrue(any("standard RJ45" in item for item in self.validate(profile)))

    def test_line_rate_table_rejects_incorrect_pps(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["line_rate_reference"][0]["theoretical_pps"] += 1
        self.assertTrue(any("incorrect theoretical_pps" in item for item in self.validate(profile)))

    def test_line_rate_table_requires_all_speed_and_frame_pairs(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["line_rate_reference"].pop()
        self.assertTrue(any("cover all 12" in item for item in self.validate(profile)))

    def test_required_competitive_benchmark_targets_cannot_be_removed(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["proposed_targets"] = [
            item for item in profile["proposed_targets"]
            if item["metric"] != "update-interruption-recovery-success"
        ]
        self.assertTrue(any("benchmark target contract is missing" in item for item in self.validate(profile)))

    def test_benchmark_target_ids_must_be_unique(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["proposed_targets"].append(copy.deepcopy(profile["proposed_targets"][0]))
        self.assertTrue(any("benchmark target metric IDs must be unique" in item for item in self.validate(profile)))

    def test_component_ids_must_be_unique(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["trust_inventory"][1]["component_id"] = profile["trust_inventory"][0]["component_id"]
        self.assertTrue(any("component IDs must be unique" in item for item in self.validate(profile)))

    def test_all_behavior_changing_components_must_be_present(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["trust_inventory"] = profile["trust_inventory"][:-1]
        self.assertTrue(any("11-component contract" in item for item in self.validate(profile)))

    def test_component_cannot_claim_measured_without_digest(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["trust_inventory"][0]["coverage"] = "measured"
        profile["trust_inventory"][0]["measurement_status"] = "measured"
        self.assertTrue(any("cannot claim measured" in item for item in self.validate(profile)))

    def test_switch_firmware_cannot_be_promoted_from_vendor_documented(self) -> None:
        profile = copy.deepcopy(self.profile)
        switch = next(x for x in profile["trust_inventory"] if x["component_id"] == "mxl862xx-switch-fw")
        switch["coverage"] = "authenticated_not_measured"
        self.assertTrue(any("MxL862xx must not be promoted" in item for item in self.validate(profile)))

    def test_qinq_negative_control_cannot_be_removed(self) -> None:
        profile = copy.deepcopy(self.profile)
        for suite in profile["suites"]:
            for test in suite["tests"]:
                if test["test_id"] == "switch-vlan-tag-preservation":
                    test["negative_controls"] = ["No VLAN leak."]
        self.assertTrue(any("QinQ" in item for item in self.validate(profile)))

    def test_profile_cannot_self_promote_to_qualified(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["status"] = "physical_testing"
        self.assertTrue(any("must remain draft_not_qualified" in item for item in self.validate(profile)))

    def test_profile_cannot_claim_deployment_authorization(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["non_claims"] = [
            item for item in profile["non_claims"]
            if "not deployment-authorized" not in item.lower()
        ]
        self.assertTrue(any("disclaim deployment authorization" in item for item in self.validate(profile)))


if __name__ == "__main__":
    unittest.main()
