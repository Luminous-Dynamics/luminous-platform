# Independent Certificate Profile v0.1

**Status:** proposed format boundary; current Python prototype is research-only.

## 1. Producer/checker split

The execution planner is an untrusted producer. It may use heuristics, parallel search, floating-point prefilters or hardware-specific optimizations, provided its final certificate is checked by a smaller implementation that does not call the planner.

The certificate should contain the exact mathematical problem, route/profile identities, set-representation metadata, proposed answer, per-stage/per-generator bounds, objective/limits, and enough derivation data for the checker to validate the claim.

The checker must be deterministic, resource-bounded and fail closed. A timeout, unsupported schema, unsupported operation or resource cap is `UNKNOWN/ABSTAIN`, never acceptance.

## 2. Current CRF-RC prototype v1

The prototype certificate schema is `org.luminous-dynamics.crf-polytope-certificate.v1`. It embeds:

- a vector-affine input with canonical reduced rational coefficients;
- paired coherent and boxing matrices for each polytope generator;
- fixed-cardinality source-retention objective and optional component limits;
- a qualification-artifact digest reference;
- planner claims and digests.

The stand-alone Python checker imports only the Python standard library. It rejects duplicate JSON keys, floats, non-canonical rational strings, invalid dimensions, duplicate identifiers, invalid `Q >= |P|` matrices, digest mismatch and resource-cap exhaustion. It recomputes all generator bounds and exhaustively enumerates small source subsets to verify the selected optimum.

## 3. What acceptance means

A successful check means only:

> The claimed plan is the exact selected optimum for the exact rational problem embedded in this certificate, over the declared convex hull of paired map generators, under the stated convexity theorem and resource limits.

It does **not** mean:

- the external qualification artifact exists or is authentic;
- the physical system's true dynamics are contained in the declared polytope;
- two sensors share the same latent disturbance;
- a statistical coverage claim has been validated;
- energy/latency values are physically measured or calibrated;
- the result is safe to actuate;
- the certificate was signed by an authorized issuer.

The certificate digest is a content hash, not a digital signature. Publisher identity, artifact provenance, observer identity, calibration truth, authorization and effect finality are different claims and must remain separate.

## 4. Required next assurance steps

1. Implement a separately maintained Rust checker with no shared planner code.
2. Publish cross-language exact test vectors, including Unicode IDs and large rationals.
3. Fuzz malformed JSON, schema confusion, duplicate keys, huge values and semantic mutations.
4. Prove or machine-check the convexity lemma and checker soundness in a proof assistant or verified language.
5. Independently review the physical qualification method; cryptographic authenticity does not establish metrological truth.
6. Add a signed provenance envelope only as an additional layer with pinned issuer/trust roots and revocation, never as a replacement for arithmetic or physical validation.

## 5. Related approaches

The architecture is consistent with the established untrusted-producer/small-checker pattern found in exact optimization certificates and recent formal verification systems. This proposal does not claim to invent independent checking, exact rational certificates or formal reachability certification.
