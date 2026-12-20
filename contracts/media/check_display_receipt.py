#!/usr/bin/env python3
"""Dependency-free smoke checks for the display evidence receipt contract.

Run from the repository root:
    python3 contracts/media/check_display_receipt.py

This checks evidence-class separation and the synthetic fixture. It is not a
full JSON Schema Draft 2020-12 validator and does not certify measurements.
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent


def load_json(path: str) -> dict[str, Any]:
    with (ROOT / path).open("r", encoding="utf-8") as source:
        value = json.load(source)
    if not isinstance(value, dict):
        raise AssertionError(f"{path} must contain a JSON object")
    return value


class DisplayReceiptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.schema = load_json("display-measurement-receipt-v1.schema.json")
        cls.fixture = load_json("fixtures/display-simulated.json")

    def test_schema_uses_2020_12(self) -> None:
        self.assertEqual(
            self.schema.get("$schema"),
            "https://json-schema.org/draft/2020-12/schema",
        )

    def test_all_evidence_classes_are_distinct(self) -> None:
        expected = {
            "simulated",
            "software_measured",
            "hardware_measured",
            "provider_reported",
            "user_asserted",
        }
        actual = set(self.schema["properties"]["evidence_class"]["enum"])
        self.assertEqual(actual, expected)

    def test_hardware_measurement_requires_device_and_instrument(self) -> None:
        conditions = self.schema["allOf"]
        hardware = next(
            item for item in conditions
            if item["if"]["properties"]["evidence_class"]["const"] == "hardware_measured"
        )
        required = set(hardware["then"]["required"])
        self.assertTrue({"device", "instrument", "environment"}.issubset(required))

    def test_hardware_observations_require_raw_artifact_digest(self) -> None:
        conditions = self.schema["allOf"]
        hardware = next(
            item for item in conditions
            if item["if"]["properties"]["evidence_class"]["const"] == "hardware_measured"
        )
        observation_required = hardware["then"]["properties"]["observations"]["items"]["required"]
        self.assertIn("raw_artifact_sha256", observation_required)

    def test_simulated_fixture_is_not_hardware_evidence(self) -> None:
        self.assertEqual(self.fixture["evidence_class"], "simulated")
        self.assertIn("simulation_config", self.fixture)
        self.assertIsNone(self.fixture.get("device"))
        self.assertIsNone(self.fixture.get("instrument"))
        self.assertEqual(self.fixture["result"]["status"], "inconclusive")

    def test_simulation_fixture_disclaims_physical_measurement(self) -> None:
        limitations = " ".join(self.fixture["result"]["limitations"]).lower()
        self.assertIn("physical display", limitations)
        self.assertIn("hardware-measured", limitations)

    def test_provider_reported_requires_provider_evidence(self) -> None:
        condition = next(
            item for item in self.schema["allOf"]
            if item["if"]["properties"]["evidence_class"]["const"] == "provider_reported"
        )
        self.assertIn("provider_evidence", condition["then"]["required"])

    def test_user_asserted_requires_declaration_metadata(self) -> None:
        condition = next(
            item for item in self.schema["allOf"]
            if item["if"]["properties"]["evidence_class"]["const"] == "user_asserted"
        )
        self.assertIn("user_assertion", condition["then"]["required"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
