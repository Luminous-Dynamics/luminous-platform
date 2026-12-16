# Benchmark and Admission Plan v0.1

**Status:** proposed research plan; no SOTA comparison has yet been performed.

## 1. Questions

1. Does a contract layer preserve soundness across heterogeneous operation and transfer boundaries?
2. Can representation selection or robust reduction improve final enclosure quality over established engines under matched budgets?
3. Is the checker overhead acceptable relative to the value of independent verification?
4. Can the physical qualification artifact justify the declared map uncertainty family on held-out conditions?

## 2. Required baselines

- Plain interval arithmetic.
- Established affine arithmetic / zonotopes.
- Constrained zonotopes and polynomial zonotopes where applicable.
- Taylor models / validated nonlinear remainder methods.
- CORA and other suitable reachability tools.
- RAZeR on the published ARCH-COMP-compatible cases where its semantics match.
- Existing native heterogeneous runtime without CRF policy checks.

Do not compare unlike proof obligations as if they were the same task. A linear paired-polytope microbenchmark is not a nonlinear reachability benchmark.

## 3. Workload design

Use public ARCH-COMP tasks and additional preregistered synthetic cases covering:

- linear chains, fan-out/rejoin and high-fan-in DAGs;
- nonlinear maps and Taylor remainder growth;
- paired coherent/boxing map uncertainty;
- common-mode cancellation, reinforcement and false-correlation controls;
- changing operating domains and calibration epochs;
- representation-size pressure and reduction budgets;
- componentwise hard limits and Pareto trade-offs.

Freeze all input problems, route profiles, tool versions, CPU affinity, memory limits and seeds. Candidate/baseline runs must use the same cases and resource caps.

## 4. Metrics

Report separately:

- enclosure width/volume or task-specific reachability metric;
- soundness violations against independent reference or exact cases;
- time-to-result and p50/p95/p99;
- peak memory and representation size;
- certificate size and checker latency;
- abstention/refinement/fallback rate;
- energy only when measured with calibrated external instrumentation and the full system boundary is included.

Do not use a compensatory scalar score that permits an unsound result to win on speed or energy.

## 5. Adversarial and negative controls

- Change one physical source at a time and test source identity/scope.
- Independent-source controls must not cancel even if labels repeat.
- Change operating domains, calibration epochs and profile bytes after plan generation.
- Mutate certificate claims and recompute the outer digest to ensure semantic recomputation is still required.
- Test malformed and resource-exhausting certificates.
- Include false, stale or incomplete qualification artifacts and ensure they cannot be upgraded to physical truth by a hash alone.

## 6. Release gates

- Zero known false admissions in the preregistered adversarial suite.
- Exact agreement with independent rational or validated numerical references on supported cases.
- A separate Rust checker and cross-language vectors.
- Independent containerized reproduction, following the spirit of ARCH-COMP repeatability.
- No performance or safety claim until matched baselines and physical measurement methods are reviewed.

## 7. Claim ceiling

Current CRF prototype metrics are synthetic software measurements. They are not SOTA results, physical energy data, production runtime measurements or independent laboratory validation.
