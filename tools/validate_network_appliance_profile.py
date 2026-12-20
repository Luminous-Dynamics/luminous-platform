#!/usr/bin/env python3
"""Validate the network-appliance qualification profile and receipt binding.

This is a static contract validator. It does not inspect or authorize hardware,
execute network tests, verify signatures, or promote maturity/deployment status.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker


ROOT = Path(__file__).resolve().parents[1]
PROFILE_PATH = ROOT / "profiles/network-appliance-bpi-r4-pro-8x-v1.json"
PROFILE_SCHEMA_PATH = ROOT / "schemas/network-appliance-qualification-profile-v1.schema.json"
RECEIPT_SCHEMA_PATH = ROOT / "schemas/community-hardware-test-receipt-v1.schema.json"

REQUIRED_TEST_IDS = frozenset({
    "identity-board-revision",
    "identity-image-firmware",
    "boot-chain-inventory",
    "secure-boot-invalid-image",
    "boot-anti-rollback",
    "boot-interrupted-update-recovery",
    "switch-port-pair-matrix",
    "switch-tagged-vlan-host-arp",
    "switch-vlan-tag-preservation",
    "switch-vlan-isolation",
    "switch-dsa-firmware-regression",
    "routing-ipv4-ipv6-policy",
    "routing-conntrack-stress",
    "wan-failover-and-blackhole",
    "local-first-continuity",
    "performance-packet-size-sweep",
    "performance-tail-latency-under-load",
    "performance-thermal-soak",
    "performance-energy-per-delivered-byte",
    "performance-10g-link-stability",
    "software-baseline-provenance",
    "switch-combo-media-provisioning",
    "routing-ipv6-multiwan-failover",
    "routing-dns-policy-and-encrypted-dns",
    "management-first-boot-credential",
    "routing-overlay-segment-boundary",
})
REQUIRED_PHYSICAL_TEST_IDS = frozenset({
    "identity-board-revision",
    "identity-image-firmware",
    "boot-chain-inventory",
    "secure-boot-invalid-image",
    "boot-anti-rollback",
    "boot-interrupted-update-recovery",
    "switch-port-pair-matrix",
    "switch-tagged-vlan-host-arp",
    "switch-vlan-tag-preservation",
    "switch-vlan-isolation",
    "switch-dsa-firmware-regression",
    "routing-ipv4-ipv6-policy",
    "routing-conntrack-stress",
    "wan-failover-and-blackhole",
    "local-first-continuity",
    "performance-packet-size-sweep",
    "performance-tail-latency-under-load",
    "performance-thermal-soak",
    "performance-energy-per-delivered-byte",
    "performance-10g-link-stability",
    "switch-combo-media-provisioning",
    "routing-ipv6-multiwan-failover",
    "routing-dns-policy-and-encrypted-dns",
    "management-first-boot-credential",
    "routing-overlay-segment-boundary",
})
REQUIRED_SOFTWARE_ONLY_TEST_IDS = frozenset({
    "software-baseline-provenance",
})
REQUIRED_PORT_GROUPS = {
    "10g_combo_pairs": (2, True),
    "2_5g_lan": (4, False),
    "1g_rj45_lan": (1, False),
    "1g_fpc_lan": (1, False),
}
REQUIRED_SUITE_IDS = frozenset({
    "identity-source",
    "boot-and-lifecycle",
    "switching-vlan",
    "routing-security",
    "performance-energy",
})
REQUIRED_TARGET_METRICS = frozenset({
    "10g-combo-link-flaps",
    "component-inventory-declaration-completeness",
    "physical-test-evidence-binding",
    "update-interruption-recovery-success",
    "ipv6-multiwan-failover-parity",
    "dns-policy-enforcement-coverage",
    "software-source-manifest-completeness",
    "independent-build-artifact-reproducibility",
    "first-boot-shared-credential-exposure",
    "overlay-segment-unauthorized-flows",
    "security-advisory-package-coverage",
    "high-severity-security-remediation-hours",
    "unresolved-high-critical-advisories-at-production-release",
})
REQUIRED_ORACLE_IDS = frozenset({
    "static-config-model",
    "emulated-topology",
    "runtime-read-only-observation",
    "management-protocol-state",
    "physical-wire-witness",
    "component-assurance-verifier",
})
REQUIRED_XAP_L123_CONTROL_IDS = frozenset({
    "L1-BOOT-001", "L1-FW-002", "L1-LIFECYCLE-003",
    "L2-ADMISSION-004", "L2-LINK-005", "L2-SEG-006",
    "L3-EGRESS-007", "L3-IPV6-008", "L3-DNS-009",
})
REQUIRED_ZERO_EVENT_TRIALS = {
    "initial_hard_negative": 3000,
    "higher_assurance": 30000,
    "high_assurance_research": 300000,
}
REQUIRED_COMPONENT_IDS = frozenset({
    "soc-bootrom",
    "bl2-preloader",
    "bl31-uboot-fip",
    "kernel-dtb-rootfs",
    "mxl862xx-switch-fw",
    "mxl-dsa-driver-tagger",
    "ethernet-phy-firmware",
    "sfp-transceiver-port-mux",
    "wifi-wed-firmware",
    "boot-storage-emmc-spinand",
    "watchdog-power-debug",
})
REQUIRED_RECEIPT_DEFS = {
    "subject": {
        "portfolio_item_id",
        "manufacturer",
        "model",
        "hardware_revision",
        "unit_ref",
        "unit_identity_method",
        "firmware_components",
        "source_manifest_digest",
    },
    "campaign": {
        "campaign_id",
        "suite_id",
        "suite_version",
        "suite_source_revision",
        "suite_sha256",
        "runner_source_revision",
        "runner_sha256",
        "profile_id",
        "diagnostic_output_format",
        "diagnostic_format_revision",
        "parameters_sha256",
    },
    "environment": {
        "execution_mode",
        "host_os",
        "kernel_or_runtime",
        "architecture",
        "deployment_lock_sha256",
        "network_isolated",
        "operator_ref",
        "location_class",
        "instrumentation",
        "conditions",
    },
    "test_result": {
        "test_id",
        "test_version",
        "status",
        "expected",
        "observed_summary",
        "measurements",
        "evidence_refs",
    },
    "artifact": {
        "digest_sha256",
        "media_type",
        "purpose",
        "visibility",
        "redaction_state",
    },
}


class DuplicateJSONKeyError(ValueError):
    """Raised when a JSON object contains a duplicate key."""


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateJSONKeyError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def strict_json_loads(source: str) -> Any:
    return json.loads(source, object_pairs_hook=_unique_object)


def load_json(path: Path) -> Any:
    return strict_json_loads(path.read_text(encoding="utf-8"))


def _error(errors: list[str], message: str) -> None:
    errors.append(message)


def _validate_receipt_binding(
    profile: dict[str, Any],
    receipt_schema: dict[str, Any],
    errors: list[str],
) -> None:
    contract = profile.get("receipt_contract")
    if not isinstance(contract, dict):
        _error(errors, "receipt_contract must be an object")
        return

    schema_version = contract.get("schema_version")
    receipt_version = receipt_schema.get("properties", {}).get("schema_version", {})
    if not isinstance(receipt_version, dict) or schema_version != receipt_version.get("const"):
        _error(errors, "receipt_contract.schema_version does not match the generic receipt schema")

    subject_id = profile.get("portfolio_item_id")
    if contract.get("required_subject_portfolio_item_id") != subject_id:
        _error(errors, "receipt subject portfolio ID must exactly match portfolio_item_id")

    profile_id = profile.get("profile_id")
    if contract.get("required_campaign_profile_id") != profile_id:
        _error(errors, "receipt campaign profile ID must exactly match profile_id")

    defs = receipt_schema.get("$defs", {})
    for name, required_fields in REQUIRED_RECEIPT_DEFS.items():
        section = defs.get(name) if isinstance(defs, dict) else None
        if not isinstance(section, dict):
            _error(errors, f"generic receipt schema is missing $defs.{name}")
            continue
        actual = set(section.get("required", []))
        missing = sorted(required_fields - actual)
        if missing:
            _error(errors, f"generic receipt $defs.{name} is missing required fields: {', '.join(missing)}")

    receipt_required = set(receipt_schema.get("required", []))
    for top_level in (
        "subject", "campaign", "environment", "results",
        "overall_disposition", "evidence_class", "limitations",
        "evidence_artifacts", "review_refs",
        "deployment_authorization", "maturity_promotion",
    ):
        if top_level not in receipt_required:
            _error(errors, f"generic receipt schema no longer requires {top_level}")


def validate_profile_data(
    profile: dict[str, Any],
    profile_schema: dict[str, Any],
    receipt_schema: dict[str, Any],
) -> list[str]:
    errors: list[str] = []

    try:
        Draft202012Validator.check_schema(profile_schema)
    except Exception as exc:
        return [f"profile schema is invalid: {type(exc).__name__}"]

    validator = Draft202012Validator(profile_schema, format_checker=FormatChecker())
    for problem in sorted(validator.iter_errors(profile), key=lambda item: tuple(str(part) for part in item.absolute_path)):
        where = ".".join(str(part) for part in problem.absolute_path) or "$"
        _error(errors, f"{where}: {problem.message}")

    if not isinstance(profile, dict):
        return errors

    _validate_receipt_binding(profile, receipt_schema, errors)

    raw_suites = profile.get("suites", [])
    suites = raw_suites if isinstance(raw_suites, list) else []
    suite_ids = [
        item.get("suite_id")
        for item in suites
        if isinstance(item, dict) and isinstance(item.get("suite_id"), str)
    ]
    if len(suite_ids) != len(set(suite_ids)):
        _error(errors, "suite IDs must be unique")
    if set(suite_ids) != REQUIRED_SUITE_IDS:
        _error(errors, "suite ID set differs from the preregistered five-suite contract")

    tests = [
        test
        for suite in suites if isinstance(suite, dict)
        for test in (suite.get("tests", []) if isinstance(suite.get("tests", []), list) else [])
        if isinstance(test, dict)
    ]
    test_ids = [
        item.get("test_id")
        for item in tests
        if isinstance(item.get("test_id"), str)
    ]
    if len(test_ids) != len(set(test_ids)):
        _error(errors, "test IDs must be globally unique")
    if set(test_ids) != REQUIRED_TEST_IDS:
        missing = sorted(REQUIRED_TEST_IDS - set(test_ids))
        extra = sorted(set(test_ids) - REQUIRED_TEST_IDS)
        _error(
            errors,
            f"test ID set differs from the preregistered contract (missing={missing}, extra={extra})",
        )

    execution_by_id = {
        item.get("test_id"): item.get("execution")
        for item in tests if isinstance(item.get("test_id"), str)
    }
    for test_id in REQUIRED_PHYSICAL_TEST_IDS:
        if execution_by_id.get(test_id) not in {
            "physical_required",
            "physical_recoverable_unit",
        }:
            _error(errors, f"{test_id} must remain a physical test")

    subject = profile.get("subject", {})
    if not isinstance(subject, dict):
        subject = {}
    raw_ports = subject.get("ports", [])
    ports = raw_ports if isinstance(raw_ports, list) else []
    observed_ports = {
        item.get("port_group"): (item.get("count"), item.get("shared_resource"))
        for item in ports
        if isinstance(item, dict) and isinstance(item.get("port_group"), str)
    }
    for group, expected in REQUIRED_PORT_GROUPS.items():
        if observed_ports.get(group) != expected:
            _error(errors, f"port group {group} must remain {expected}")

    combo = next(
        (item for item in ports if isinstance(item, dict) and item.get("port_group") == "10g_combo_pairs"),
        None,
    )
    if combo and not any("mutually exclusive" in str(value).lower() for value in [combo.get("notes", "")]):
        _error(errors, "10G combo-pair exclusivity must be explicit")

    fpc = next(
        (item for item in ports if isinstance(item, dict) and item.get("port_group") == "1g_fpc_lan"),
        None,
    )
    if fpc and "not a standard RJ45 port" not in fpc.get("notes", ""):
        _error(errors, "1G FPC interface must not be represented as a standard RJ45 port")

    baselines = profile.get("external_observed_baselines", [])
    baselines = baselines if isinstance(baselines, list) else []
    for baseline in baselines:
        if not isinstance(baseline, dict):
            continue
        if baseline.get("evidence_quality") != "informal_uncontrolled_external_observation":
            _error(errors, "external community baseline must retain informal_uncontrolled_external_observation quality")
        if baseline.get("admissible_for_formal_ranking") is not False:
            _error(errors, "uncontrolled external observation cannot be admitted to formal SOTA ranking")
        if not any("not scientific" in str(item).lower() or "not fully specified" in str(item).lower() for item in baseline.get("limitations", [])):
            _error(errors, "external community baseline must disclose missing methodology/reproducibility")
    test_ids_in_profile = {
        test.get("test_id")
        for suite in profile.get("suites", []) if isinstance(suite, dict)
        for test in suite.get("tests", []) if isinstance(test, dict) and isinstance(test.get("test_id"), str)
    }
    if "performance-10g-link-stability" not in test_ids_in_profile:
        _error(errors, "10G combo link-stability physical test is required")
    target_lookup = {
        target.get("metric"): target
        for target in profile.get("proposed_targets", [])
        if isinstance(target, dict) and isinstance(target.get("metric"), str)
    }
    link_stability_target = target_lookup.get("10g-combo-link-flaps")
    if (
        not isinstance(link_stability_target, dict)
        or link_stability_target.get("target") != 0
        or link_stability_target.get("unit") != "unplanned_link_down_or_retrain_events"
        or "10 minutes" not in str(link_stability_target.get("conditions", ""))
        or "five independent repetitions" not in str(link_stability_target.get("conditions", ""))
    ):
        _error(errors, "10G combo link-stability target must require zero flaps over 10 minutes and five independent repetitions")

    software_baselines = profile.get("software_baselines", [])
    software_baselines = software_baselines if isinstance(software_baselines, list) else []
    baseline_ids = [item.get("baseline_id") for item in software_baselines if isinstance(item, dict) and isinstance(item.get("baseline_id"), str)]
    if len(baseline_ids) != len(set(baseline_ids)):
        _error(errors, "software baseline IDs must be unique")
    expected_baseline_ids = {"openwrt-upstream-base-v25.12.6", "bpirouteros-v1.6.1", "openwrt-main-development-snapshot-2026-12-20"}
    if set(baseline_ids) != expected_baseline_ids:
        _error(errors, "software baseline inventory must include exact upstream OpenWrt and BpiRouterOS v1.6.1 baselines")
    baseline_map = {item.get("baseline_id"): item for item in software_baselines if isinstance(item, dict) and isinstance(item.get("baseline_id"), str)}
    main_snapshot = baseline_map.get("openwrt-main-development-snapshot-2026-12-20", {})
    if isinstance(main_snapshot, dict):
        if main_snapshot.get("source_revision") != "cd4969f6e6867d1fe743af8c5cae6cf124bec559":
            _error(errors, "OpenWrt main snapshot must remain pinned to the reviewed current-main source revision")
        if main_snapshot.get("role") != "upstream_os_development_snapshot":
            _error(errors, "current OpenWrt main snapshot must remain distinct from a release baseline")
        if main_snapshot.get("admissible_for_software_comparison") is not True or main_snapshot.get("admissible_for_physical_qualification") is not False:
            _error(errors, "current OpenWrt main snapshot is software-source evidence only")
        main_limitations = main_snapshot.get("documented_product_limitations", [])
        if not any("DO NOT SUBMIT" in str(item) and "mainline Linux" in str(item) for item in main_limitations):
            _error(errors, "current OpenWrt main baseline must disclose MxL pending/backport claim ceiling")
        coverage = main_snapshot.get("test_coverage", {})
        if not isinstance(coverage, dict) or coverage.get("physical_board_acceptance") != "not_reported_in_this_profile":
            _error(errors, "current OpenWrt main source snapshot must not imply physical board acceptance")
    vendor = baseline_map.get("bpirouteros-v1.6.1", {})
    if isinstance(vendor, dict):
        if vendor.get("source_revision") != "f6efe3b5a4f5df68327fc59a16639f527d349518" or vendor.get("release") != "v1.6.1":
            _error(errors, "BpiRouterOS baseline must remain pinned to the reviewed v1.6.1 source revision")
        if vendor.get("board_patch_file_count") != 87:
            _error(errors, "BpiRouterOS 8X board patch count must remain pinned at 87")
        series = vendor.get("mxl_patch_series", {})
        if not isinstance(series, dict) or (series.get("file_count") != 41 or series.get("do_not_submit_patch_count") != 3 or len(series.get("do_not_submit_patches", [])) != 3):
            _error(errors, "BpiRouterOS MxL862xx series must preserve 41 patches including three DO-NOT-SUBMIT patches")
        ui = vendor.get("proprietary_ui", {})
        if not isinstance(ui, dict) or (ui.get("present") is not True or ui.get("redistribution_status") != "prior_written_permission_required_for_redistribution_sublicensing_sale_or_white_label_derivative"):
            _error(errors, "vendor proprietary UI must retain its explicit prior-written-permission boundary")
        closure = vendor.get("source_closure", {})
        if not isinstance(closure, dict) or (closure.get("network_fetch_required") is not True or closure.get("byte_identical_output_claimed") is not False or closure.get("source_delivery_record_present") is not False or closure.get("original_firmware_input_lock_present") is not False):
            _error(errors, "BpiRouterOS source closure must not be described as hermetic or byte-identical")
        if vendor.get("admissible_for_software_comparison") is not True or vendor.get("admissible_for_physical_qualification") is not False:
            _error(errors, "vendor baseline is software-comparison evidence only, not physical qualification evidence")
        limitations = vendor.get("documented_product_limitations", [])
        for pair in [("Multi-WAN failover","IPv4-only"),("DNS-over-HTTPS","cannot block"),("bidirectional","Tailscale"),("full","install"),("2.5G","optical")]:
            if not any(pair[0].lower() in str(item).lower() and pair[1].lower() in str(item).lower() for item in limitations):
                _error(errors, f"BpiRouterOS baseline is missing documented limitation: {pair[0]} {pair[1]}")
        coverage = vendor.get("test_coverage", {})
        if not isinstance(coverage, dict) or coverage.get("physical_board_acceptance") != "not_reported_in_this_profile":
            _error(errors, "vendor software baseline must not claim physical board acceptance")
        if isinstance(coverage, dict) and not all("test" in str(item).lower() or "patch" in str(item).lower() for item in coverage.get("static_test_paths", [])):
            _error(errors, "vendor static test paths must remain identified as software-level tests")
    test_exec = {test.get("test_id"): test.get("execution") for suite in profile.get("suites", []) if isinstance(suite, dict) for test in suite.get("tests", []) if isinstance(test, dict) and isinstance(test.get("test_id"), str)}
    for test_id in REQUIRED_SOFTWARE_ONLY_TEST_IDS:
        if test_exec.get(test_id) != "software_only":
            _error(errors, f"{test_id} must remain software_only and cannot masquerade as a physical test")
    for test_id in ("switch-combo-media-provisioning","routing-ipv6-multiwan-failover","routing-dns-policy-and-encrypted-dns"):
        if test_exec.get(test_id) != "physical_required":
            _error(errors, f"{test_id} must remain physical_required for the exact appliance product profile")

    test_map = {
        test.get("test_id"): test
        for suite in profile.get("suites", []) if isinstance(suite, dict)
        for test in suite.get("tests", []) if isinstance(test, dict) and isinstance(test.get("test_id"), str)
    }
    credential_test = test_map.get("management-first-boot-credential", {})
    if not isinstance(credential_test, dict) or credential_test.get("execution") != "physical_required":
        _error(errors, "first-boot credential acceptance must remain physical_required")
    elif not any("shared/default" in str(credential_test.get("acceptance", "")).lower() or "shared/default" in str(credential_test.get("objective", "")).lower() for _ in [0]):
        _error(errors, "first-boot credential test must explicitly prohibit shared/default credentials")
    overlay_test = test_map.get("routing-overlay-segment-boundary", {})
    if not isinstance(overlay_test, dict) or overlay_test.get("execution") != "physical_required":
        _error(errors, "overlay segment boundary acceptance must remain physical_required")
    elif not all(term in str(overlay_test.get("acceptance", "")).lower() for term in ("guest", "iot", "management", "bidirectional")):
        _error(errors, "overlay segment test must exercise Guest, IoT, management and bidirectional policy")

    for metric_id, required_phrase in (
        ("first-boot-shared-credential-exposure", "zero shared/default"),
        ("overlay-segment-unauthorized-flows", "zero unauthorized"),
    ):
        target = target_lookup.get(metric_id)
        if not isinstance(target, dict) or target.get("target") != 0:
            _error(errors, f"{metric_id} must retain a zero-event target")
        elif required_phrase not in str(target.get("conditions", "")).lower():
            _error(errors, f"{metric_id} must preserve its explicit security condition")

    security = profile.get("security_advisory_snapshot", {})
    if not isinstance(security, dict):
        security = {}
    if security.get("snapshot_date") != "2026-12-20":
        _error(errors, "security advisory snapshot date must match the reviewed source snapshot")
    if security.get("vendor_source_baseline_id") != "bpirouteros-v1.6.1":
        _error(errors, "security advisory snapshot must bind to the vendor software baseline")
    if security.get("openwrt_release_tag") != "v25.12.6":
        _error(errors, "security advisory snapshot must preserve the exact vendor OpenWrt release base")
    packages_raw = security.get("package_source_assessments", [])
    packages = packages_raw if isinstance(packages_raw, list) else []
    package_map = {item.get("package"): item for item in packages if isinstance(item, dict)}
    advisories = security.get("advisories", [])
    advisories = advisories if isinstance(advisories, list) else []
    advisory_ids = [item.get("id") for item in advisories if isinstance(item, dict)]
    expected_advisory_ids = {"GHSA-mj72-jhc6-x82j","GHSA-prm4-4v9v-r56r","GHSA-w2jm-pvcf-5gwp","GHSA-43f3-wqwg-9588"}
    if set(advisory_ids) != expected_advisory_ids or len(advisory_ids) != len(set(advisory_ids)):
        _error(errors, "security advisory snapshot must preserve exactly the four 2026-12-19 OpenWrt GHSA records")
    severity_by_id = {item.get("id"): item.get("severity") for item in advisories if isinstance(item, dict)}
    if severity_by_id.get("GHSA-prm4-4v9v-r56r") != "high":
        _error(errors, "procd hotplug environment advisory must retain High severity")
    advisory_by_id = {item.get("id"): item for item in advisories if isinstance(item, dict)}
    expected_package_by_advisory = {
        "GHSA-mj72-jhc6-x82j": "procd",
        "GHSA-prm4-4v9v-r56r": "procd",
        "GHSA-w2jm-pvcf-5gwp": "ustream-ssl",
        "GHSA-43f3-wqwg-9588": "libiwinfo",
    }
    expected_advisory_uri_prefix = "https://github.com/openwrt/openwrt/security/advisories/"
    for advisory_id, package_name in expected_package_by_advisory.items():
        item = advisory_by_id.get(advisory_id)
        if not isinstance(item, dict):
            continue
        if item.get("package") != package_name:
            _error(errors, f"{advisory_id} must remain bound to package {package_name}")
        if item.get("advisory_uri") != expected_advisory_uri_prefix + advisory_id:
            _error(errors, f"{advisory_id} must retain its canonical upstream advisory URI")
        package_record = package_map.get(package_name)
        if isinstance(package_record, dict) and item.get("vendor_source_version") != package_record.get("vendor_source_version"):
            _error(errors, f"{advisory_id} vendor package version must match the package-source assessment")
    if any(item.get("source_range_assessment") != "affected" for item in advisories if isinstance(item, dict)):
        _error(errors, "vendor source package revisions must remain marked in the affected range")
    if any(item.get("image_status") not in {"not_verified_without_installed_image_manifest","package_selected_by_public_8x_configuration_image_manifest_unverified"} for item in advisories if isinstance(item, dict)):
        _error(errors, "advisory records must not claim flashed-image verification without an image manifest")
    if set(package_map) != {"procd", "ustream-ssl", "libiwinfo"}:
        _error(errors, "security advisory snapshot must contain procd, ustream-ssl and libiwinfo assessments")
    expected_package_state = {
        "procd": ("2026.03.13~58eb263d-r1", "2026.03.13~58eb263d-r2", "5299b4cf6ea646515f92b23bd01167ff835d4f29", "2026.12.14~e9c33ebe", "2190f98aec7663d1484b0de0bfc6f731bd888bfa"),
        "ustream-ssl": ("2026.03.01~99f1c0db-r1", "2026.03.01~99f1c0db-r2", "7f9fa5fa0fb6f50fd2553288aec826434db6421e", "2026.12.16~56be6cb4", "5e5b4b3dbeaef80b9eddaf3079f7b99f0d2a605f"),
        "libiwinfo": ("2026.05.26~66bdd1a0-r1", "2026.12.16~fddb8642", "b0bd55820215ecef8677cee9447219ea806ec4fc", "2026.12.16~fddb8642", "15eec4dfb4605d4a9fc69a02ffc9f508c5b45843"),
    }
    for package, (vendor_version, fixed_version, fix_commit, main_version, main_commit) in expected_package_state.items():
        item = package_map.get(package)
        if not isinstance(item, dict):
            continue
        if item.get("vendor_source_version") != vendor_version:
            _error(errors, f"{package} vendor baseline version differs from the reviewed v1.6.1 source")
        if item.get("fixed_stable_branch_version") != fixed_version or item.get("fixed_stable_branch_commit") != fix_commit:
            _error(errors, f"{package} stable branch fix reference/version drifted")
        if item.get("fixed_current_main_version") != main_version or item.get("fixed_current_main_commit") != main_commit:
            _error(errors, f"{package} current-main fixed source version/commit drifted")
        if item.get("source_assessment") != "affected_source_package_revision":
            _error(errors, f"{package} source revision must remain recorded in the affected range")
        if item.get("vendor_public_source_has_specific_backport") is not False:
            _error(errors, f"{package} vendor public source assessment must disclose no specific backport found")
    iwinfo = package_map.get("libiwinfo", {})
    if isinstance(iwinfo, dict) and "CONFIG_PACKAGE_iwinfo=y" not in str(iwinfo.get("vendor_image_selection", "")):
        _error(errors, "libiwinfo assessment must retain the explicit 8X package selection")
    admission = security.get("release_admission", {})
    if not isinstance(admission, dict) or "blocked" not in str(admission.get("current_vendor_baseline_disposition", "")).lower():
        _error(errors, "vendor release baseline must remain blocked pending fixed packages or explicit review")
    if not isinstance(admission, dict) or "not_verified" not in str(admission.get("package_manifest_status", "")).lower():
        _error(errors, "installed image package manifest must remain unverified until a build/image receipt is supplied")
    rem = security.get("remediation_targets", {})
    if not isinstance(rem, dict) or rem.get("high_severity_hours") != 72 or rem.get("critical_severity_hours") != 24 or rem.get("moderate_severity_days") != 14:
        _error(errors, "security remediation time targets must remain 24h critical / 72h high / 14d moderate")

    security_targets = {
        target.get("metric"): target
        for target in profile.get("proposed_targets", [])
        if isinstance(target, dict) and isinstance(target.get("metric"), str)
    }
    for metric in ("security-advisory-package-coverage","unresolved-high-critical-advisories-at-production-release"):
        if not isinstance(security_targets.get(metric), dict) or security_targets[metric].get("target") != 0 and metric == "unresolved-high-critical-advisories-at-production-release":
            _error(errors, f"{metric} must preserve its security release gate")
    for metric, expected in (("security-advisory-package-coverage",1),("high-severity-security-remediation-hours",72),("unresolved-high-critical-advisories-at-production-release",0)):
        if not isinstance(security_targets.get(metric), dict) or security_targets[metric].get("target") != expected:
            _error(errors, f"{metric} target differs from the preregistered security policy")

    oracle_items = profile.get("assurance_oracles", [])
    oracle_items = oracle_items if isinstance(oracle_items, list) else []
    oracle_ids = [
        item.get("oracle_id")
        for item in oracle_items
        if isinstance(item, dict) and isinstance(item.get("oracle_id"), str)
    ]
    if len(oracle_ids) != len(set(oracle_ids)):
        _error(errors, "assurance oracle IDs must be unique")
    if set(oracle_ids) != REQUIRED_ORACLE_IDS:
        _error(errors, "assurance oracle inventory must preserve the six declared oracle IDs")
    oracle_map = {
        item.get("oracle_id"): item
        for item in oracle_items
        if isinstance(item, dict) and isinstance(item.get("oracle_id"), str)
    }
    static_oracle = oracle_map.get("static-config-model", {})
    if isinstance(static_oracle, dict):
        if "physical_forwarding_pass" not in static_oracle.get("prohibited_claims", []):
            _error(errors, "static configuration analysis must not claim physical forwarding")
        if not any("OpenWrt" in str(item) and "DSA" in str(item) for item in static_oracle.get("limitations", [])):
            _error(errors, "static model must disclose OpenWrt/DSA parser limitations")
    emulated_oracle = oracle_map.get("emulated-topology", {})
    if isinstance(emulated_oracle, dict) and (
        emulated_oracle.get("evidence_class") != "emulated"
        or emulated_oracle.get("state") != "planned_not_integrated"
    ):
        _error(errors, "Containerlab/FRR oracle must remain emulated and not integrated")
    physical_oracle = oracle_map.get("physical-wire-witness", {})
    if isinstance(physical_oracle, dict) and physical_oracle.get("state") != "required_for_physical_network_claims":
        _error(errors, "physical wire witness must remain required for physical network claims")
    component_oracle = oracle_map.get("component-assurance-verifier", {})
    if isinstance(component_oracle, dict) and component_oracle.get("state") != "required_for_device_assurance_claims":
        _error(errors, "component appraisal must remain required for device assurance claims")

    mapping = profile.get("assurance_mapping", {})
    if not isinstance(mapping, dict):
        mapping = {}
    controls = mapping.get("controls", [])
    control_ids = [
        item.get("control_id")
        for item in controls
        if isinstance(item, dict) and isinstance(item.get("control_id"), str)
    ] if isinstance(controls, list) else []
    if len(control_ids) != len(set(control_ids)):
        _error(errors, "XAP L1-L3 control IDs must be unique")
    if set(control_ids) != REQUIRED_XAP_L123_CONTROL_IDS:
        _error(errors, "XAP mapping must preserve the nine source L1-L3 control IDs exactly")
    for item in controls if isinstance(controls, list) else []:
        if not isinstance(item, dict):
            continue
        ids = item.get("test_ids", [])
        if not isinstance(ids, list) or not all(isinstance(test_id, str) for test_id in ids):
            _error(errors, f"{item.get('control_id')} test_ids must be an array of strings")
            continue
        unknown_tests = sorted(set(ids) - REQUIRED_TEST_IDS)
        if unknown_tests:
            _error(errors, f"{item.get('control_id')} maps undeclared appliance tests: {unknown_tests}")
        if item.get("profile_scope") == "not_covered_by_device_profile" and ids:
            _error(errors, f"{item.get('control_id')} is marked not_covered but maps tests")
        if item.get("profile_scope") != "not_covered_by_device_profile" and not ids:
            _error(errors, f"{item.get('control_id')} has no test IDs; mark it not_covered_by_device_profile")
        if item.get("osi_layer") not in {1, 2, 3}:
            _error(errors, f"{item.get('control_id')} must map to OSI L1, L2 or L3")
    expected_deployment_id = "luminous-l2l3-deployment-profile"
    deployment = mapping.get("deployment_profile", {})
    if not isinstance(deployment, dict) or deployment.get("profile_id") != expected_deployment_id:
        _error(errors, "assurance mapping must reference the canonical NET-OSI-001 deployment profile")
    expected_order = ["exact_device_and_component_evidence","net_osi_001_deployment_scope_profile","xap_cross_layer_assurance_graph"]
    if mapping.get("composition_order") != expected_order:
        _error(errors, "device → deployment → XAP evidence composition order must remain explicit")
    deployment_owner = mapping.get("deployment_profile", {})
    deployment_owner_uri = deployment_owner.get("owner_issue", "") if isinstance(deployment_owner, dict) else ""
    if not isinstance(deployment_owner_uri, str) or not deployment_owner_uri.endswith("/issues/499"):
        _error(errors, "NET-OSI-001 ownership reference /issues/499 is required")

    stats = profile.get("statistical_policy", {})
    if not isinstance(stats, dict):
        stats = {}
    if stats.get("confidence_level") != 0.95:
        _error(errors, "statistical policy must preserve one-sided 95% confidence")
    zero_policy = stats.get("zero_event_bound", {})
    if not isinstance(zero_policy, dict) or zero_policy.get("method") != "one_sided_exact_binomial_clopper_pearson":
        _error(errors, "zero-event confidence method must remain exact one-sided binomial")
    campaigns = zero_policy.get("campaigns", []) if isinstance(zero_policy, dict) else []
    campaign_map = {
        item.get("name"): item
        for item in campaigns if isinstance(item, dict) and isinstance(item.get("name"), str)
    }
    for name, minimum in REQUIRED_ZERO_EVENT_TRIALS.items():
        item = campaign_map.get(name)
        if not isinstance(item, dict) or item.get("trials") != minimum or item.get("maximum_false_accepts") != 0:
            _error(errors, f"statistical zero-event campaign {name} must retain {minimum} trials and zero allowed false accepts")
        elif item.get("one_sided_upper_bound_fraction", 1) >= 0.001 * (3000 / minimum):
            _error(errors, f"statistical zero-event campaign {name} has an overstated confidence bound")
    positive = stats.get("positive_control_policy", {})
    if not isinstance(positive, dict) or positive.get("minimum_trials", 0) < 300:
        _error(errors, "positive-control policy must retain at least 300 legitimate cases")
    if not isinstance(positive, dict) or positive.get("zero_rejection_upper_bound_at_300", 1) >= 0.01:
        _error(errors, "positive-control 0/300 upper bound must be below 1%")
    performance = stats.get("performance_repeatability", {})
    if not isinstance(performance, dict):
        performance = {}
    if performance.get("minimum_independent_repetitions", 0) < 5:
        _error(errors, "performance tests require at least five independent repetitions")
    if performance.get("minimum_latency_observations_for_p99_9", 0) < 1_000_000:
        _error(errors, "p99.9 requires at least one million raw latency observations")
    if performance.get("do_not_average_percentile_values") is not True:
        _error(errors, "per-run percentile values must not be averaged")
    packet_loss = stats.get("packet_loss_policy", {})
    if not isinstance(packet_loss, dict) or packet_loss.get("report_zero_loss_as_observed_zero_not_absolute_zero") is not True:
        _error(errors, "packet loss claims must distinguish observed zero from absolute zero")
    vlan_policy = stats.get("vlan_negative_policy", {})
    if not isinstance(vlan_policy, dict) or vlan_policy.get("require_attempt_count_per_case") is not True or vlan_policy.get("require_wire_observer") is not True:
        _error(errors, "VLAN negative controls require per-case denominators and wire observation")

    targets_raw = profile.get("proposed_targets", [])
    targets = targets_raw if isinstance(targets_raw, list) else []
    target_metrics = [
        item.get("metric")
        for item in targets
        if isinstance(item, dict) and isinstance(item.get("metric"), str)
    ]
    if len(target_metrics) != len(set(target_metrics)):
        _error(errors, "benchmark target metric IDs must be unique")
    if not REQUIRED_TARGET_METRICS.issubset(set(target_metrics)):
        missing_metrics = sorted(REQUIRED_TARGET_METRICS - set(target_metrics))
        _error(errors, f"benchmark target contract is missing: {missing_metrics}")

    inventory_raw = profile.get("trust_inventory", [])
    inventory = inventory_raw if isinstance(inventory_raw, list) else []
    component_ids = [
        item.get("component_id")
        for item in inventory
        if isinstance(item, dict) and isinstance(item.get("component_id"), str)
    ]
    if len(component_ids) != len(set(component_ids)):
        _error(errors, "component IDs must be unique")
    if set(component_ids) != REQUIRED_COMPONENT_IDS:
        missing_components = sorted(REQUIRED_COMPONENT_IDS - set(component_ids))
        extra_components = sorted(set(component_ids) - REQUIRED_COMPONENT_IDS)
        _error(
            errors,
            f"component inventory differs from the preregistered 11-component contract "
            f"(missing={missing_components}, extra={extra_components})",
        )
    for item in inventory:
        if not isinstance(item, dict):
            continue
        component_id = item.get("component_id", "<unknown>")
        coverage = item.get("coverage")
        provenance = item.get("provenance_status")
        digest = item.get("firmware_digest")
        signature = str(item.get("signature_status", "")).lower()
        measurement = str(item.get("measurement_status", "")).lower()
        if coverage == "measured":
            if measurement != "measured" or not isinstance(digest, str):
                _error(errors, f"{component_id} cannot claim measured without a digest and measured-state evidence")
        if coverage == "authenticated_not_measured":
            if not any(term in signature for term in ("verified_off_device", "verified_on_device", "trusted_metadata_and_payload_verified")):
                _error(errors, f"{component_id} cannot claim authenticated_not_measured without signature verification evidence")
        if "verified on device" in signature or "verified_on_device" in signature:
            if not isinstance(digest, str):
                _error(errors, f"{component_id} cannot claim on-device firmware verification without a digest")
        if coverage == "source_observed" and provenance not in {
            "source_build_recipe_observed",
            "source_release_observed",
        }:
            _error(errors, f"{component_id} source_observed coverage requires source provenance")
        if coverage == "vendor_documented" and provenance not in {
            "vendor_documented",
            "vendor_distribution_metadata_present",
        }:
            _error(errors, f"{component_id} vendor_documented coverage requires a vendor source")
    switch_component = next(
        (item for item in inventory if isinstance(item, dict) and item.get("component_id") == "mxl862xx-switch-fw"),
        None,
    )
    if switch_component:
        if switch_component.get("coverage") != "vendor_documented":
            _error(errors, "MxL862xx must not be promoted beyond vendor_documented without physical evidence")
        if switch_component.get("firmware_digest") is not None:
            _error(errors, "MxL862xx digest must remain null until exact installed payload is verified")
        if "not verified" not in str(switch_component.get("signature_status", "")).lower():
            _error(errors, "MxL862xx row must disclose that exact payload/device binding is not verified")

    expected_rates = {
        (speed, frame)
        for speed in ("10GbE", "2.5GbE", "1GbE")
        for frame in (64, 1518, 1522, 1526)
    }
    actual_rates: set[tuple[str, int]] = set()
    raw_rates = profile.get("line_rate_reference", [])
    for item in (raw_rates if isinstance(raw_rates, list) else []):
        if not isinstance(item, dict):
            _error(errors, "line-rate reference entries must be objects")
            continue
        speed = item.get("link_speed")
        frame = item.get("frame_size_bytes")
        if not isinstance(speed, str) or speed not in {"10GbE", "2.5GbE", "1GbE"} or type(frame) is not int:
            continue
        key = (speed, frame)
        if key in actual_rates:
            _error(errors, f"duplicate line-rate reference: {key}")
        actual_rates.add(key)
        gbps = {"10GbE": 10.0, "2.5GbE": 2.5, "1GbE": 1.0}[speed]
        on_wire = frame + 20
        expected_pps = int(gbps * 1_000_000_000 / (on_wire * 8) + 0.5)
        if item.get("on_wire_bytes") != on_wire:
            _error(errors, f"line-rate {key} has incorrect on_wire_bytes")
        if item.get("theoretical_pps") != expected_pps:
            _error(errors, f"line-rate {key} has incorrect theoretical_pps")

    if actual_rates != expected_rates:
        _error(errors, "line-rate table must cover all 12 speed/frame combinations exactly")

    test_by_id = {
        item.get("test_id"): item
        for item in tests if isinstance(item.get("test_id"), str)
    }
    arp_test = test_by_id.get("switch-tagged-vlan-host-arp", {})
    arp_controls = arp_test.get("negative_controls", []) if isinstance(arp_test, dict) else []
    if not any("SVI" in str(item) or "router" in str(item).lower() for item in arp_controls):
        _error(errors, "same-VLAN ARP test must retain the router-SVI false-positive control")

    tag_test = test_by_id.get("switch-vlan-tag-preservation", {})
    tag_controls = tag_test.get("negative_controls", []) if isinstance(tag_test, dict) else []
    if not any("QinQ" in str(item) for item in tag_controls):
        _error(errors, "VLAN tag test must retain the QinQ tag-loss negative control")

    if profile.get("status") != "draft_not_qualified":
        _error(errors, "candidate profile must remain draft_not_qualified until physical gates are evidenced")
    if subject.get("physical_identity_state") != "vendor_documented_only":
        _error(errors, "uninspected candidate must remain vendor_documented_only")
    if not any("not secure-boot qualified" in item.lower() for item in profile.get("non_claims", [])):
        _error(errors, "profile must explicitly disclaim secure-boot qualification")
    if not any("not deployment-authorized" in item.lower() for item in profile.get("non_claims", [])):
        _error(errors, "profile must explicitly disclaim deployment authorization")

    return errors



def validate_receipt_data(
    receipt: dict[str, Any],
    receipt_schema: dict[str, Any],
    profile: dict[str, Any],
) -> list[str]:
    """Validate a generic hardware receipt against this profile's declared suite."""
    errors: list[str] = []
    try:
        Draft202012Validator.check_schema(receipt_schema)
    except Exception as exc:
        return [f"generic receipt schema is invalid: {type(exc).__name__}"]

    validator = Draft202012Validator(receipt_schema, format_checker=FormatChecker())
    for problem in sorted(
        validator.iter_errors(receipt),
        key=lambda item: tuple(str(part) for part in item.absolute_path),
    ):
        where = ".".join(str(part) for part in problem.absolute_path) or "$"
        _error(errors, f"receipt {where}: {problem.message}")

    if not isinstance(receipt, dict):
        return errors

    subject = receipt.get("subject", {})
    campaign = receipt.get("campaign", {})
    environment = receipt.get("environment", {})
    results = receipt.get("results", [])
    artifacts = receipt.get("evidence_artifacts", [])
    if not isinstance(subject, dict) or not isinstance(campaign, dict) or not isinstance(environment, dict):
        _error(errors, "receipt subject, campaign and environment must be objects")
        return errors
    if not isinstance(results, list) or not isinstance(artifacts, list):
        _error(errors, "receipt results and evidence_artifacts must be arrays")
        return errors

    if subject.get("portfolio_item_id") != profile.get("portfolio_item_id"):
        _error(errors, "receipt subject.portfolio_item_id does not match the profile")
    if subject.get("manufacturer") != profile.get("subject", {}).get("manufacturer"):
        _error(errors, "receipt subject.manufacturer does not match the profile")
    if subject.get("model") != profile.get("subject", {}).get("model"):
        _error(errors, "receipt subject.model does not match the profile")
    if campaign.get("profile_id") != profile.get("profile_id"):
        _error(errors, "receipt campaign.profile_id does not match the profile")

    suite_map = {
        suite.get("suite_id"): suite
        for suite in profile.get("suites", [])
        if isinstance(suite, dict) and isinstance(suite.get("suite_id"), str)
    }
    suite_id = campaign.get("suite_id")
    suite = suite_map.get(suite_id)
    if suite is None:
        _error(errors, "receipt campaign.suite_id is not declared by the profile")
        declared_test_ids: set[str] = set()
    else:
        declared_test_ids = {
            test.get("test_id")
            for test in suite.get("tests", [])
            if isinstance(test, dict) and isinstance(test.get("test_id"), str)
        }

    result_ids = [
        item.get("test_id")
        for item in results
        if isinstance(item, dict) and isinstance(item.get("test_id"), str)
    ]
    if len(result_ids) != len(set(result_ids)):
        _error(errors, "receipt result test IDs must be unique")
    undeclared = sorted(set(result_ids) - declared_test_ids)
    if undeclared:
        _error(errors, f"receipt contains test IDs outside the selected suite: {undeclared}")

    execution_mode = environment.get("execution_mode")
    physical_modes = {"physical_bench", "field_observation", "independent_lab"}
    synthetic_modes = {"static", "unit_test", "vm_simulated"}
    physical_passes = [
        item
        for item in results
        if isinstance(item, dict)
        and isinstance(item.get("test_id"), str)
        and item.get("test_id") in REQUIRED_PHYSICAL_TEST_IDS
        and item.get("status") == "pass"
    ]

    if physical_passes and isinstance(execution_mode, str) and execution_mode in synthetic_modes:
        _error(errors, "synthetic/static/unit-test environment cannot pass a physical-only test")
    if physical_passes and (not isinstance(execution_mode, str) or execution_mode not in physical_modes):
        _error(errors, "physical-only test pass requires physical_bench, field_observation or independent_lab")
    if physical_passes and receipt.get("record_status") == "synthetic_example":
        _error(errors, "synthetic_example receipt cannot report a physical test pass")
    if physical_passes:
        if environment.get("network_isolated") is not True:
            _error(errors, "physical test pass requires an isolated qualification network")
        identity_method = subject.get("unit_identity_method")
        if not isinstance(identity_method, str) or identity_method in {"synthetic_fixture", "unknown"}:
            _error(errors, "physical test pass requires a non-synthetic unit identity method")
        if str(subject.get("hardware_revision", "")).lower() in {"", "unknown", "unknown_until_physical_inspection"}:
            _error(errors, "physical test pass requires an observed hardware revision")
        if subject.get("source_manifest_digest") is None:
            _error(errors, "physical test pass requires a source manifest digest")
        if campaign.get("suite_source_revision") is None or campaign.get("runner_source_revision") is None:
            _error(errors, "physical test pass requires exact suite and runner source revisions")
        evidence_class = receipt.get("evidence_class")
        if not isinstance(evidence_class, str) or evidence_class not in {
            "bench_measured", "field_observed", "independently_reviewed_qualified"
        }:
            _error(errors, "physical test pass requires a physical evidence class")
        if not environment.get("instrumentation"):
            _error(errors, "physical test pass requires identified instrumentation")

    expected_components = REQUIRED_COMPONENT_IDS
    firmware_components = subject.get("firmware_components", [])
    component_ids = [
        item.get("component")
        for item in firmware_components
        if isinstance(item, dict) and isinstance(item.get("component"), str)
    ] if isinstance(firmware_components, list) else []
    if physical_passes and set(component_ids) != expected_components:
        missing = sorted(expected_components - set(component_ids))
        extra = sorted(set(component_ids) - expected_components)
        _error(errors, f"physical receipt firmware inventory does not match profile (missing={missing}, extra={extra})")

    artifact_digests = {
        item.get("digest_sha256")
        for item in artifacts
        if isinstance(item, dict) and isinstance(item.get("digest_sha256"), str)
    }
    for result in results:
        if not isinstance(result, dict) or result.get("status") != "pass":
            continue
        refs = result.get("evidence_refs", [])
        if not isinstance(refs, list) or not refs:
            _error(errors, f"passing test {result.get('test_id')} has no evidence_refs")
        elif not all(isinstance(ref, str) for ref in refs) or not set(refs).issubset(artifact_digests):
            _error(errors, f"passing test {result.get('test_id')} references evidence absent from evidence_artifacts")

    if receipt.get("overall_disposition") == "pass":
        if not declared_test_ids or set(result_ids) != declared_test_ids:
            _error(errors, "overall pass requires an explicit result for every test in the selected suite")
        if any(item.get("status") != "pass" for item in results if isinstance(item, dict)):
            _error(errors, "overall pass cannot include failed, skipped, not_run or indeterminate tests")

    if receipt.get("deployment_authorization") != "not_conveyed":
        _error(errors, "hardware receipt must never convey deployment authorization")
    if receipt.get("maturity_promotion") != "none":
        _error(errors, "hardware receipt must never promote hardware maturity")

    return errors

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--receipt",
        type=Path,
        help="Optional generic hardware receipt to validate against the profile.",
    )
    args = parser.parse_args(argv)

    try:
        profile = load_json(PROFILE_PATH)
        profile_schema = load_json(PROFILE_SCHEMA_PATH)
        receipt_schema = load_json(RECEIPT_SCHEMA_PATH)
        receipt = load_json(args.receipt) if args.receipt else None
    except (OSError, UnicodeError, json.JSONDecodeError, DuplicateJSONKeyError) as exc:
        print(f"ERROR: could not load profile or receipt contracts ({type(exc).__name__})")
        return 2

    errors = validate_profile_data(profile, profile_schema, receipt_schema)
    if args.receipt and receipt is not None:
        errors.extend(validate_receipt_data(receipt, receipt_schema, profile))
    if errors:
        for message in errors:
            print(f"ERROR: {message}")
        return 1

    suite_count = len(profile["suites"])
    test_count = sum(len(item["tests"]) for item in profile["suites"])
    print(
        "PASS: "
        f"{profile['profile_id']} | {suite_count} suites | {test_count} tests | "
        f"{len(profile['trust_inventory'])} component records | "
        f"{len(profile['line_rate_reference'])} line-rate references | "
        + ("profile-bound receipt valid" if args.receipt else "generic receipt binding valid")
        + " | physical claims remain unqualified"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
