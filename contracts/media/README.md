# Luminous Media contract fixtures

This directory contains versioned JSON Schema contracts and synthetic fixtures for the first interoperability boundary.

## Contracts

- provider-capability-v1.schema.json: adapter capability declarations. These are not provider attestations and do not establish a user's subscription.
- availability-observation-v1.schema.json: a time-bounded offer observation. It intentionally contains no entitlement field.
- display-measurement-receipt-v1.schema.json: a reproducibility receipt that keeps simulated, software-measured, hardware-measured, provider-reported and user-asserted evidence separate.

## Fixtures

- provider-unknown.json: all provider capabilities are unknown. A consumer must not treat unknown as supported.
- availability-stale.json: an old offer says available but is marked stale. A consumer must not display it as a current verified offer.
- availability-unknown.json: no reliable offer status exists.
- display-simulated.json: synthetic test receipt; explicitly not a hardware measurement.

All fixtures are synthetic and use reserved example.invalid URLs. They are not real streaming-provider data.

## Validation

Validate schemas as JSON Schema Draft 2020-12. A conforming consumer should:
1. reject objects that do not validate against the schema;
2. preserve the difference between supported, unsupported and unknown;
3. keep availability separate from household entitlement;
4. mark a stale or unknown offer as uncertain;
5. never infer playback success from a launch intent.

The contracts are a research baseline, not a provider API specification, legal opinion, or claim of production qualification. They should be versioned and reviewed before implementation.

## Local smoke checks

Run the dependency-free contract/fixture invariant checks with:

```bash
python3 contracts/media/check_contracts.py
```

This is a focused smoke test, not a full JSON Schema Draft 2020-12 validator. Use a conforming JSON Schema validator for complete schema validation and provider adapters for real integration conformance.

## Display evidence receipt smoke checks

Run the dependency-free evidence-class checks with:

```bash
python3 contracts/media/check_display_receipt.py
```

This checks that hardware evidence requires device/instrument metadata and raw observation digests, and that the synthetic display fixture is explicitly simulated and inconclusive. It is not a full JSON Schema validator or a calibration certification.
