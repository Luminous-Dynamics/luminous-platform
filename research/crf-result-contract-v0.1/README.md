# CRF result-contract runtime — research proposal v0.1

**Status:** draft research proposal only. No platform code or production trust boundary changes are proposed by this document set.

This proposal explores an optional result-assurance adapter for heterogeneous computation. An application describes the result it needs and the conditions under which it may be used; a runtime may select among qualified CPU, GPU, FPGA, analog, photonic or other execution routes. A result is admitted only when the declared mathematical contract is satisfied and the evidence needed by that contract is present.

The proposal is aligned with the Platform's existing research conventions: evaluator truth, participant receipts, independent observations, workload identity and authorization/finality remain separate evidence planes. It does not create a new host authority, effect broker or mutation path.

## Why this belongs in the Platform research area

The Platform already hosts research-only evaluation work in `research/continuous-opsbench-v0.1` and act-bound finality analysis in `research/agent-effect-gate-v0.1`. Those documents explicitly state their claim ceilings and distinguish provenance, workload identity, authorization, effect finality and service truth. CRF adds a proposed numerical/result-quality plane; it must not collapse into any of those existing assertions.

## Proposal components

- `COMPUTATION_CONTRACT_PROFILE_V0.1.md` — request/result contract and route-admission interface.
- `INDEPENDENT_CERTIFICATE_PROFILE_V0.1.md` — portable certificate shape, checker boundary and physical-qualification distinction.
- `BENCHMARK_AND_ADMISSION_PLAN_V0.1.md` — matched baselines, benchmark controls, adversarial corpus and go/no-go gates.

## Claim ceiling

This is an architecture and evaluation proposal. The current external research prototype is a Python model for exact rational examples. It is not integrated with StarPU, Legion, CORA, RAZeR, MLIR or a physical device. Its portable checker is implementation-separated from its planner but is not formally verified, third-party audited or yet implemented in Rust. It does not prove that physical dynamics belong to a declared uncertainty set, nor does it authenticate physical truth merely by checking a hash.

No throughput, energy, safety, SOTA or production-readiness claim is made.
