# Computation Contract Profile v0.1

**Status:** proposed, research-only interface. No platform integration is implemented.

## 1. Purpose

Represent the result an application requires independently from the hardware route used to produce it. The runtime may consider heterogeneous routes, but route cost is optimized only after every hard result requirement is satisfied.

A contract is not an execution authorization. It governs whether a computed result may be consumed under a declared numerical/evidence policy; it does not authorize host, fleet, tenant or external service mutations.

## 2. Contract object

A versioned request should bind:

- `contract_id` and `schema_version`;
- exact input/artifact digest and operation-graph digest;
- result shape, units, coordinate/frame conventions and semantic version;
- deterministic error envelope, or a separately typed statistical claim with explicit confidence/coverage method;
- operating-domain constraints and required calibration generation;
- maximum latency, energy and memory budgets, each with measurement semantics;
- required evidence tier and independent-checker profile;
- allowed route families and explicit exclusions;
- expiry, policy epoch and revocation context.

Do not silently convert a statistical confidence interval into a deterministic worst-case bound, or vice versa.

## 3. Candidate route record

Every candidate route profile should be content-addressed and identify:

- operation and implementation/version digest;
- device/runtime identity and relevant firmware/configuration digest;
- input/output domains and dimensional units;
- calibrated deterministic error set or a typed statistical characterization;
- physical noise-source identities, scope and decorrelation residuals where qualified;
- transfer/conversion profiles for every substrate boundary;
- energy/latency/memory measurement method and calibration generation;
- profile authority, validator identity, validity interval and revocation epoch.

An identifier or signature is not proof that a physical calibration is scientifically valid. The profile must reference a qualification artifact whose method and applicability can be evaluated independently.

## 4. Composition semantics

Composition must preserve the distinction between:

1. coherent shared-source terms;
2. independent residuals;
3. deterministic numerical remainder;
4. statistical uncertainty;
5. model-form or unmodeled effects.

When source identity or scope cannot be established, the safe default is to treat occurrences as independent or abstain if correlation is required. A repeated label alone must never create cancellation.

For a paired coherent/boxed map family `(P,Q)`, require `Q >= |P|` componentwise. For an affine objective over a declared convex hull of paired maps, exact worst-case checking at the supplied generators is valid under the specified CRF-RC theorem. The contract must carry the complete map family and the external qualification reference that purports to justify its applicability.

The contract layer must not claim that the digest of a qualification artifact proves the physical set-inclusion proposition. Physical validity remains an external metrology and independent-observation question.

## 5. Admission state machine

The proposed result states are:

- `ADMITTED`: all hard numerical, domain, evidence and policy predicates pass;
- `REFINE`: the result may be improved by a more precise route within the same contract;
- `FALLBACK`: a separately qualified route must be used;
- `ABSTAIN`: evidence, source identity, model domain or composition is insufficient;
- `REJECTED`: a hard requirement or integrity check failed.

Cost optimization occurs only among admissible candidates. A low energy or latency value cannot compensate for a failed error/domain/evidence requirement.

## 6. Platform boundaries

- The contract layer is read-only with respect to host/fleet state.
- It does not mint act-bound authorization, consume an execution handle, commit a participant effect or assert service recovery.
- Existing Platform mechanisms remain authoritative for those concerns.
- An `ADMITTED` numerical result is not an instruction to perform an external effect.
- Failure to verify a result denies that result's use under the contract; it must not make host boot or unrelated platform availability depend on this research component.

## 7. Open questions

- Which existing numerical engine should own each set representation and reachability operation?
- How should a contract encode stochastic model error without confusing it with deterministic enclosure?
- What common-cause/independence analysis is sufficient before two physical channels share a noise-source symbol?
- Which certificate claims are compact enough for edge deployments?
- What is the minimum independent checker trusted computing base?
