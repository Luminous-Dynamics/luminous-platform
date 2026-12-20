#!/usr/bin/env python3
"""Dependency-free smoke tests for the Luminous Media JSON contracts.

Run from any working directory:
    python3 contracts/media/check_contracts.py

This checks the repository's schemas and synthetic fixtures for the invariants
that must remain explicit at the adapter boundary. It is not a replacement for
a full JSON Schema Draft 2020-12 validator or provider conformance testing.
"""

from __future__ import annotations

import json
import unittest
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent


def read_json(name: str) -> dict[str, Any]:
    with (ROOT / name).open("r", encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise AssertionError(f"{name} must contain a JSON object")
    return value


class MediaContractSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.provider_schema = read_json("provider-capability-v1.schema.json")
        cls.availability_schema = read_json("availability-observation-v1.schema.json")
        cls.provider_unknown = read_json("fixtures/provider-unknown.json")
        cls.availability_stale = read_json("fixtures/availability-stale.json")
        cls.availability_unknown = read_json("fixtures/availability-unknown.json")

    def test_both_schemas_pin_json_schema_draft_2020_12(self) -> None:
        expected = "https://json-schema.org/draft/2020-12/schema"
        self.assertEqual(self.provider_schema.get("$schema"), expected)
        self.assertEqual(self.availability_schema.get("$schema"), expected)

    def test_top_level_objects_reject_unreviewed_fields(self) -> None:
        self.assertIs(self.provider_schema.get("additionalProperties"), False)
        self.assertIs(self.availability_schema.get("additionalProperties"), False)

    def test_provider_fixture_declares_every_capability_unknown(self) -> None:
        properties = self.provider_schema["properties"]["capabilities"]
        required = properties["required"]
        enum = properties["properties"]["catalog_search"]["enum"]
        self.assertEqual(enum, ["supported", "unsupported", "unknown"])
        self.assertEqual(set(self.provider_unknown["capabilities"]), set(required))
        self.assertTrue(
            all(value == "unknown" for value in self.provider_unknown["capabilities"].values())
        )

    def test_unknown_capability_is_not_a_supported_value(self) -> None:
        enum = self.provider_schema["properties"]["capabilities"]["properties"]["catalog_search"]["enum"]
        self.assertNotIn("enabled", enum)
        self.assertNotIn("available", enum)

    def test_availability_is_separate_from_entitlement(self) -> None:
        properties = self.availability_schema["properties"]
        self.assertNotIn("entitlement", properties)
        self.assertNotIn("subscription_credentials", properties)
        self.assertNotIn("password", properties)

    def test_stale_offer_remains_explicitly_stale(self) -> None:
        self.assertEqual(self.availability_stale["availability"], "available")
        self.assertEqual(self.availability_stale["data_freshness"], "stale")
        self.assertIsNotNone(self.availability_stale["valid_until"])

    def test_unknown_offer_remains_unknown(self) -> None:
        self.assertEqual(self.availability_unknown["availability"], "unknown")
        self.assertEqual(self.availability_unknown["data_freshness"], "unknown")
        self.assertEqual(self.availability_unknown["offer_type"], "unknown")

    def test_fixture_required_fields_are_present(self) -> None:
        for name, schema, fixture in (
            ("provider-unknown", self.provider_schema, self.provider_unknown),
            ("availability-stale", self.availability_schema, self.availability_stale),
            ("availability-unknown", self.availability_schema, self.availability_unknown),
        ):
            missing = set(schema["required"]) - set(fixture)
            self.assertFalse(missing, f"{name} fixture is missing: {sorted(missing)}")

    def test_fixture_timestamps_are_parseable(self) -> None:
        for fixture in (
            self.provider_unknown,
            self.availability_stale,
            self.availability_unknown,
        ):
            timestamp = fixture["observed_at"].replace("Z", "+00:00")
            parsed = datetime.fromisoformat(timestamp)
            self.assertIsNotNone(parsed.tzinfo, "timestamps must include a timezone")

    def test_fixture_sources_are_reserved_synthetic_domains(self) -> None:
        for fixture in (self.availability_stale, self.availability_unknown):
            uri = fixture["source"].get("source_uri", "")
            self.assertIn("example.invalid", uri)

    def test_credentials_are_not_provider_profile_fields(self) -> None:
        properties = self.provider_schema["properties"]
        for forbidden in ("password", "credentials", "access_token", "refresh_token"):
            self.assertNotIn(forbidden, properties)

    def test_provider_capability_schema_requires_expiry_and_evidence(self) -> None:
        required = set(self.provider_schema["required"])
        self.assertIn("observed_at", required)
        self.assertIn("expires_at", required)
        self.assertIn("evidence", required)


if __name__ == "__main__":
    unittest.main(verbosity=2)
