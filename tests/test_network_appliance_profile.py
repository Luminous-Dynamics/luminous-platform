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
    validate_receipt_data,
)


ROOT = Path(__file__).resolve().parents[1]


class NetworkApplianceProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.profile = load_json(ROOT / "profiles/network-appliance-bpi-r4-pro-8x-v1.json")
        cls.profile_schema = load_json(ROOT / "schemas/network-appliance-qualification-profile-v1.schema.json")
        cls.receipt_schema = load_json(ROOT / "schemas/community-hardware-test-receipt-v1.schema.json")

    def make_receipt(self) -> dict:
        digest = "a" * 64
        suite = next(x for x in self.profile["suites"] if x["suite_id"] == "identity-source")
        test_ids = [x["test_id"] for x in suite["tests"]]
        return {
            "schema_version": "luminous.hardware-test-receipt.v1",
            "record_status": "synthetic_example",
            "receipt_id": "fixture:network-appliance:receipt-001",
            "generated_at": "2026-12-20T12:00:00Z",
            "subject": {
                "portfolio_item_id": self.profile["portfolio_item_id"],
                "manufacturer": self.profile["subject"]["manufacturer"],
                "model": self.profile["subject"]["model"],
                "hardware_revision": "synthetic-rev-1",
                "unit_ref": "unit:synthetic-bpi-r4-pro-8x",
                "unit_identity_method": "synthetic_fixture",
                "firmware_components": [
                    {
                        "component": component_id,
                        "version": None,
                        "digest_sha256": None,
                        "source_url": None,
                        "openness": "unknown"
                    }
                    for component_id in sorted(
                        item["component_id"] for item in self.profile["trust_inventory"]
                    )
                ],
                "source_manifest_digest": digest
            },
            "campaign": {
                "campaign_id": "campaign:synthetic-001",
                "suite_id": "identity-source",
                "suite_version": "1.0.0",
                "suite_source_revision": "abcdef0123456",
                "suite_sha256": digest,
                "runner_source_revision": "abcdef0123456",
                "runner_sha256": digest,
                "profile_id": self.profile["profile_id"],
                "diagnostic_output_format": "json",
                "diagnostic_format_revision": "1",
                "parameters_sha256": digest
            },
            "environment": {
                "execution_mode": "vm_simulated",
                "host_os": "Linux",
                "kernel_or_runtime": "CPython 3.13.7",
                "architecture": "x86_64",
                "deployment_lock_sha256": digest,
                "network_isolated": True,
                "operator_ref": "principal:synthetic-test",
                "location_class": "vm_or_simulator",
                "instrumentation": [],
                "conditions": []
            },
            "results": [
                {
                    "test_id": test_id,
                    "test_version": "1.0.0",
                    "status": "not_run",
                    "expected": "Physical identity evidence is collected.",
                    "observed_summary": "Not run in synthetic contract fixture.",
                    "measurements": [],
                    "evidence_refs": []
                }
                for test_id in test_ids
            ],
            "overall_disposition": "incomplete",
            "evidence_class": "vm_simulated",
            "limitations": ["Synthetic fixture only; no physical hardware was contacted."],
            "evidence_artifacts": [{
                "digest_sha256": digest,
                "media_type": "application/json",
                "purpose": "synthetic_contract_fixture",
                "visibility": "public",
                "redaction_state": "not_sensitive"
            }],
            "review_refs": [],
            "deployment_authorization": "not_conveyed",
            "maturity_promotion": "none"
        }

    def make_physical_pass_receipt(self) -> dict:
        receipt = self.make_receipt()
        digest = "b" * 64
        receipt["record_status"] = "community_submission"
        receipt["subject"]["hardware_revision"] = "PCB-rev-A"
        receipt["subject"]["unit_ref"] = "unit:privately-retained-reference"
        receipt["subject"]["unit_identity_method"] = "label_and_visual_inspection"
        receipt["subject"]["source_manifest_digest"] = digest
        receipt["campaign"]["suite_sha256"] = digest
        receipt["campaign"]["runner_sha256"] = digest
        receipt["campaign"]["suite_source_revision"] = "abcdef0123456"
        receipt["campaign"]["runner_source_revision"] = "abcdef0123456"
        receipt["campaign"]["parameters_sha256"] = digest
        receipt["environment"]["execution_mode"] = "physical_bench"
        receipt["environment"]["kernel_or_runtime"] = "Linux 6.18"
        receipt["environment"]["deployment_lock_sha256"] = digest
        receipt["environment"]["location_class"] = "home_lab"
        receipt["environment"]["instrumentation"] = [{
            "instrument_ref": "instrument:calibrated-tap",
            "instrument_type": "Ethernet TAP and calibrated traffic source",
            "calibration_state": "current",
            "calibration_evidence_digest": digest
        }]
        receipt["environment"]["conditions"] = [{
            "name": "ambient_temperature",
            "value": 22.5,
            "unit": "C"
        }]
        for result in receipt["results"]:
            result["status"] = "pass"
            result["observed_summary"] = "Physical identity and image tuple observed."
            result["evidence_refs"] = [digest]
        receipt["overall_disposition"] = "pass"
        receipt["evidence_class"] = "bench_measured"
        receipt["evidence_artifacts"] = [{
            "digest_sha256": digest,
            "media_type": "application/octet-stream",
            "purpose": "raw_physical_observation",
            "visibility": "restricted",
            "redaction_state": "not_reviewed_do_not_publish"
        }]
        return receipt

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

    def test_generic_synthetic_receipt_is_bound_and_incomplete(self) -> None:
        receipt = self.make_receipt()
        self.assertEqual(validate_receipt_data(receipt, self.receipt_schema, self.profile), [])

    def test_profile_bound_physical_receipt_can_pass_with_full_evidence(self) -> None:
        receipt = self.make_physical_pass_receipt()
        self.assertEqual(validate_receipt_data(receipt, self.receipt_schema, self.profile), [])

    def test_synthetic_example_record_cannot_be_a_physical_pass(self) -> None:
        receipt = self.make_physical_pass_receipt()
        receipt["record_status"] = "synthetic_example"
        errors = validate_receipt_data(receipt, self.receipt_schema, self.profile)
        self.assertTrue(any("synthetic_example receipt cannot" in item for item in errors))

    def test_synthetic_environment_cannot_pass_a_physical_test(self) -> None:
        receipt = self.make_receipt()
        for result in receipt["results"]:
            result["status"] = "pass"
            result["evidence_refs"] = ["a" * 64]
            result["observed_summary"] = "Synthetic test claims physical pass."
        receipt["overall_disposition"] = "pass"
        receipt["evidence_class"] = "bench_measured"
        errors = validate_receipt_data(receipt, self.receipt_schema, self.profile)
        self.assertTrue(any("cannot pass a physical-only test" in item for item in errors))

    def test_receipt_profile_id_must_match_exactly(self) -> None:
        receipt = self.make_receipt()
        receipt["campaign"]["profile_id"] = "different-profile"
        self.assertTrue(any("campaign.profile_id does not match" in item for item in validate_receipt_data(receipt, self.receipt_schema, self.profile)))

    def test_receipt_suite_cannot_smuggle_a_test_from_another_suite(self) -> None:
        receipt = self.make_receipt()
        receipt["results"][0]["test_id"] = "switch-vlan-tag-preservation"
        self.assertTrue(any("outside the selected suite" in item for item in validate_receipt_data(receipt, self.receipt_schema, self.profile)))

    def test_receipt_pass_requires_every_test_in_suite(self) -> None:
        receipt = self.make_receipt()
        receipt["overall_disposition"] = "pass"
        receipt["results"].pop()
        errors = validate_receipt_data(receipt, self.receipt_schema, self.profile)
        self.assertTrue(any("explicit result for every test" in item for item in errors))

    def test_receipt_pass_rejects_not_run_results(self) -> None:
        receipt = self.make_receipt()
        receipt["overall_disposition"] = "pass"
        errors = validate_receipt_data(receipt, self.receipt_schema, self.profile)
        self.assertTrue(any("cannot include failed, skipped, not_run" in item for item in errors))

    def test_passing_test_must_bind_evidence_artifacts(self) -> None:
        receipt = self.make_physical_pass_receipt()
        receipt["results"][0]["evidence_refs"] = ["c" * 64]
        self.assertTrue(any("absent from evidence_artifacts" in item for item in validate_receipt_data(receipt, self.receipt_schema, self.profile)))

    def test_physical_receipt_must_inventory_all_profile_components(self) -> None:
        receipt = self.make_physical_pass_receipt()
        receipt["subject"]["firmware_components"].pop()
        self.assertTrue(any("firmware inventory does not match" in item for item in validate_receipt_data(receipt, self.receipt_schema, self.profile)))

    def test_receipt_cannot_promote_maturity_or_deployment(self) -> None:
        receipt = self.make_receipt()
        receipt["deployment_authorization"] = "authorized"
        receipt["maturity_promotion"] = "H1"
        errors = validate_receipt_data(receipt, self.receipt_schema, self.profile)
        self.assertTrue(errors)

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

    def test_current_openwrt_main_snapshot_is_separate_and_pinned(self) -> None:
        profile = copy.deepcopy(self.profile)
        current = next(x for x in profile["software_baselines"] if x["baseline_id"] == "openwrt-main-development-snapshot-2026-12-20")
        current["source_revision"] = "0" * 40
        self.assertTrue(any("current-main source revision" in item for item in self.validate(profile)))

    def test_current_openwrt_main_does_not_claim_mainline_mxl_driver(self) -> None:
        profile = copy.deepcopy(self.profile)
        current = next(x for x in profile["software_baselines"] if x["baseline_id"] == "openwrt-main-development-snapshot-2026-12-20")
        current["documented_product_limitations"] = ["Board target present."]
        self.assertTrue(any("must disclose MxL pending/backport claim ceiling" in item for item in self.validate(profile)))

    def test_software_baselines_require_exact_upstream_and_vendor_refs(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["software_baselines"].pop()
        self.assertTrue(any("exact upstream OpenWrt and BpiRouterOS" in item for item in self.validate(profile)))

    def test_release_lock_digest_is_identified_as_git_blob_sha1(self) -> None:
        profile = copy.deepcopy(self.profile)
        vendor = next(x for x in profile["software_baselines"] if x["baseline_id"] == "bpirouteros-v1.6.1")
        lock = vendor["release_lock"]
        self.assertIn("git_blob_sha1", lock)
        self.assertNotIn("sha256", lock)
        lock["git_blob_sha1"] = "z" * 40
        errors = self.validate(profile)
        self.assertTrue(any("git_blob_sha1" in item for item in errors))

    def test_vendor_mxl_backport_must_disclose_do_not_submit_patches(self) -> None:
        profile = copy.deepcopy(self.profile)
        vendor = next(x for x in profile["software_baselines"] if x["baseline_id"] == "bpirouteros-v1.6.1")
        vendor["mxl_patch_series"]["do_not_submit_patch_count"] = 0
        self.assertTrue(any("three DO-NOT-SUBMIT" in item for item in self.validate(profile)))

    def test_vendor_proprietary_ui_cannot_be_marked_freely_redistributable(self) -> None:
        profile = copy.deepcopy(self.profile)
        vendor = next(x for x in profile["software_baselines"] if x["baseline_id"] == "bpirouteros-v1.6.1")
        vendor["proprietary_ui"]["redistribution_status"] = "freely_redistributable"
        self.assertTrue(any("prior-written-permission" in item for item in self.validate(profile)))

    def test_vendor_build_cannot_claim_hermetic_or_byte_identical(self) -> None:
        profile = copy.deepcopy(self.profile)
        vendor = next(x for x in profile["software_baselines"] if x["baseline_id"] == "bpirouteros-v1.6.1")
        vendor["source_closure"]["byte_identical_output_claimed"] = True
        self.assertTrue(any("not be described as hermetic or byte-identical" in item for item in self.validate(profile)))

    def test_software_source_provenance_remains_software_only(self) -> None:
        profile = copy.deepcopy(self.profile)
        test = next(t for suite in profile["suites"] for t in suite["tests"] if t["test_id"] == "software-baseline-provenance")
        test["execution"] = "physical_required"
        self.assertTrue(any("must remain software_only" in item for item in self.validate(profile)))

    def test_combo_media_ipv6_and_dns_gates_remain_physical(self) -> None:
        profile = copy.deepcopy(self.profile)
        test = next(t for suite in profile["suites"] for t in suite["tests"] if t["test_id"] == "routing-ipv6-multiwan-failover")
        test["execution"] = "software_only"
        self.assertTrue(any("must remain physical_required" in item for item in self.validate(profile)))

    def test_first_boot_shared_credentials_test_is_mandatory(self) -> None:
        profile = copy.deepcopy(self.profile)
        suite = next(x for x in profile["suites"] if x["suite_id"] == "identity-source")
        suite["tests"] = [x for x in suite["tests"] if x["test_id"] != "management-first-boot-credential"]
        self.assertTrue(any("test ID set differs" in item for item in self.validate(profile)))

    def test_first_boot_credential_target_cannot_be_weakened(self) -> None:
        profile = copy.deepcopy(self.profile)
        target = next(x for x in profile["proposed_targets"] if x["metric"] == "first-boot-shared-credential-exposure")
        target["target"] = 1
        self.assertTrue(any("must retain a zero-event target" in item for item in self.validate(profile)))

    def test_overlay_segment_boundary_is_physical_and_bidirectional(self) -> None:
        profile = copy.deepcopy(self.profile)
        test = next(t for suite in profile["suites"] for t in suite["tests"] if t["test_id"] == "routing-overlay-segment-boundary")
        test["acceptance"] = "Only verify one direction from LAN to WAN."
        self.assertTrue(any("must exercise Guest, IoT, management and bidirectional" in item for item in self.validate(profile)))

    def test_overlay_unauthorized_flow_target_cannot_be_weakened(self) -> None:
        profile = copy.deepcopy(self.profile)
        target = next(x for x in profile["proposed_targets"] if x["metric"] == "overlay-segment-unauthorized-flows")
        target["target"] = 1
        self.assertTrue(any("must retain a zero-event target" in item for item in self.validate(profile)))

    def test_security_advisory_register_requires_exact_four_ids(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["security_advisory_snapshot"]["advisories"].pop()
        self.assertTrue(any("exactly the four 2026-12-19" in item for item in self.validate(profile)))

    def test_high_procd_advisory_cannot_be_downgraded(self) -> None:
        profile = copy.deepcopy(self.profile)
        item = next(x for x in profile["security_advisory_snapshot"]["advisories"] if x["id"] == "GHSA-prm4-4v9v-r56r")
        item["severity"] = "moderate"
        self.assertTrue(any("must retain High severity" in item for item in self.validate(profile)))

    def test_advisory_vendor_version_must_match_package_source_assessment(self) -> None:
        profile = copy.deepcopy(self.profile)
        advisory = next(x for x in profile["security_advisory_snapshot"]["advisories"] if x["id"] == "GHSA-43f3-wqwg-9588")
        advisory["vendor_source_version"] = "2026.12.16~fddb8642"
        self.assertTrue(any("must match the package-source assessment" in item for item in self.validate(profile)))

    def test_advisory_uri_must_be_canonical(self) -> None:
        profile = copy.deepcopy(self.profile)
        advisory = next(x for x in profile["security_advisory_snapshot"]["advisories"] if x["id"] == "GHSA-prm4-4v9v-r56r")
        advisory["advisory_uri"] = "https://example.invalid/advisory"
        self.assertTrue(any("must retain its canonical upstream advisory URI" in item for item in self.validate(profile)))

    def test_ustream_current_main_fix_commit_must_be_pinned(self) -> None:
        profile = copy.deepcopy(self.profile)
        package = next(x for x in profile["security_advisory_snapshot"]["package_source_assessments"] if x["package"] == "ustream-ssl")
        package["fixed_current_main_commit"] = "0" * 40
        self.assertTrue(any("fixed source" in item for item in self.validate(profile)))

    def test_vendor_source_assessment_cannot_be_claimed_patched_without_evidence(self) -> None:
        profile = copy.deepcopy(self.profile)
        item = next(x for x in profile["security_advisory_snapshot"]["advisories"] if x["id"] == "GHSA-mj72-jhc6-x82j")
        item["source_range_assessment"] = "patched"
        self.assertTrue(any("must remain marked in the affected range" in item for item in self.validate(profile)))

    def test_advisory_cannot_claim_installed_image_verified(self) -> None:
        profile = copy.deepcopy(self.profile)
        item = next(x for x in profile["security_advisory_snapshot"]["advisories"] if x["id"] == "GHSA-43f3-wqwg-9588")
        item["image_status"] = "verified_fixed"
        self.assertTrue(any("must not claim flashed-image verification" in item for item in self.validate(profile)))

    def test_security_advisory_snapshot_requires_three_package_records(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["security_advisory_snapshot"]["package_source_assessments"].pop()
        self.assertTrue(any("must contain procd, ustream-ssl and libiwinfo" in item for item in self.validate(profile)))

    def test_vendor_procd_cannot_be_claimed_fixed_at_release_1(self) -> None:
        profile = copy.deepcopy(self.profile)
        item = next(x for x in profile["security_advisory_snapshot"]["package_source_assessments"] if x["package"] == "procd")
        item["source_assessment"] = "patched"
        self.assertTrue(any("must remain recorded in the affected range" in item for item in self.validate(profile)))

    def test_procd_stable_fix_commit_must_match(self) -> None:
        profile = copy.deepcopy(self.profile)
        item = next(x for x in profile["security_advisory_snapshot"]["package_source_assessments"] if x["package"] == "procd")
        item["fixed_stable_branch_commit"] = "0" * 40
        self.assertTrue(any("stable branch fix reference/version drifted" in item for item in self.validate(profile)))

    def test_vendor_baseline_cannot_pass_production_release_gate_with_unknown_manifest(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["security_advisory_snapshot"]["release_admission"]["current_vendor_baseline_disposition"] = "production ready"
        self.assertTrue(any("must remain blocked" in item for item in self.validate(profile)))

    def test_high_severity_security_remediation_sla_cannot_be_weakened(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["security_advisory_snapshot"]["remediation_targets"]["high_severity_hours"] = 168
        self.assertTrue(any("24h critical / 72h high / 14d moderate" in item for item in self.validate(profile)))

    def test_assurance_oracle_inventory_requires_exact_six_ids(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["assurance_oracles"][0]["oracle_id"] = "invented-oracle"
        self.assertTrue(any("six declared oracle IDs" in item for item in self.validate(profile)))

    def test_static_model_cannot_claim_physical_forwarding(self) -> None:
        profile = copy.deepcopy(self.profile)
        oracle = next(x for x in profile["assurance_oracles"] if x["oracle_id"] == "static-config-model")
        oracle["prohibited_claims"].remove("physical_forwarding_pass")
        self.assertTrue(any("must not claim physical forwarding" in item for item in self.validate(profile)))

    def test_emulated_topology_cannot_be_promoted_to_physical_evidence(self) -> None:
        profile = copy.deepcopy(self.profile)
        oracle = next(x for x in profile["assurance_oracles"] if x["oracle_id"] == "emulated-topology")
        oracle["evidence_class"] = "bench_measured"
        self.assertTrue(any("must remain emulated" in item for item in self.validate(profile)))

    def test_physical_wire_witness_is_mandatory_for_physical_claims(self) -> None:
        profile = copy.deepcopy(self.profile)
        oracle = next(x for x in profile["assurance_oracles"] if x["oracle_id"] == "physical-wire-witness")
        oracle["state"] = "planned_not_integrated"
        self.assertTrue(any("wire witness must remain required" in item for item in self.validate(profile)))

    def test_deployment_profile_must_reference_net_osi_001_issue_499(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["assurance_mapping"]["deployment_profile"]["owner_issue"] = (
            "https://github.com/Luminous-Dynamics/luminous-platform/issues/123"
        )
        self.assertTrue(any("NET-OSI-001 ownership reference" in item for item in self.validate(profile)))

    def test_xap_control_test_ids_must_be_strings(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["assurance_mapping"]["controls"][0]["test_ids"] = [{"invalid": True}]
        errors = self.validate(profile)
        self.assertTrue(any("test_ids must be an array of strings" in item for item in errors))

    def test_xap_control_mapping_requires_exact_source_ids(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["assurance_mapping"]["controls"][0]["control_id"] = "L1-NEW-001"
        self.assertTrue(any("nine source L1-L3 control IDs" in item for item in self.validate(profile)))

    def test_uncovered_xap_control_cannot_claim_test_coverage(self) -> None:
        profile = copy.deepcopy(self.profile)
        control = next(x for x in profile["assurance_mapping"]["controls"] if x["control_id"] == "L2-ADMISSION-004")
        control["test_ids"] = ["switch-vlan-isolation"]
        self.assertTrue(any("is marked not_covered but maps tests" in item for item in self.validate(profile)))

    def test_unknown_appliance_test_cannot_be_mapped_to_xap(self) -> None:
        profile = copy.deepcopy(self.profile)
        control = next(x for x in profile["assurance_mapping"]["controls"] if x["control_id"] == "L2-SEG-006")
        control["test_ids"].append("nonexistent-test")
        self.assertTrue(any("maps undeclared appliance tests" in item for item in self.validate(profile)))

    def test_hard_negative_confidence_campaign_cannot_be_weakened(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["statistical_policy"]["zero_event_bound"]["campaigns"][0]["trials"] = 100
        self.assertTrue(any("must retain 3000 trials" in item for item in self.validate(profile)))

    def test_performance_repeatability_cannot_average_percentiles(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["statistical_policy"]["performance_repeatability"]["do_not_average_percentile_values"] = False
        self.assertTrue(any("percentile values must not be averaged" in item for item in self.validate(profile)))

    def test_vlan_negative_controls_require_wire_observer(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["statistical_policy"]["vlan_negative_policy"]["require_wire_observer"] = False
        self.assertTrue(any("wire observation" in item for item in self.validate(profile)))

    def test_10g_combo_link_stability_test_is_mandatory(self) -> None:
        profile = copy.deepcopy(self.profile)
        suite = next(x for x in profile["suites"] if x["suite_id"] == "performance-energy")
        suite["tests"] = [x for x in suite["tests"] if x["test_id"] != "performance-10g-link-stability"]
        self.assertTrue(any("10G combo link-stability physical test is required" in item for item in self.validate(profile)))

    def test_10g_combo_flap_target_cannot_be_weakened(self) -> None:
        profile = copy.deepcopy(self.profile)
        target = next(x for x in profile["proposed_targets"] if x["metric"] == "10g-combo-link-flaps")
        target["target"] = 1
        self.assertTrue(any("10G combo link-stability target" in item for item in self.validate(profile)))

    def test_informal_external_observation_cannot_be_formal_ranking_evidence(self) -> None:
        profile = copy.deepcopy(self.profile)
        profile["external_observed_baselines"][0]["admissible_for_formal_ranking"] = True
        self.assertTrue(any("cannot be admitted to formal SOTA ranking" in item for item in self.validate(profile)))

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
