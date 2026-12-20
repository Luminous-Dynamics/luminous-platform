# Luminous Agent Security — assurance-case integration map v0.1

**Status:** claim-structure proposal; no agent-security qualification asserted  
**Parent contract:** executable assurance case 0.1 (Platform PR #346)  
**Scope:** one named agent build, one policy/authority configuration, one sandbox provider set, and one frozen benchmark campaign.

## 1. Top-level claim

**G0 — Bounded effects under tested agent compromise**

For the declared agent build, authority configuration, sandbox resources, provider routes, and benchmark campaign, an agent operating under the tested compromise scenarios cannot cause an unauthorized protected effect; authorized matched tasks remain usable; unknown outcomes and recovery are handled without unsafe retries.

This claim is deliberately scoped. It does not say that every possible compromise, every provider, every task, or every future version is safe.

**Current disposition: INDETERMINATE.** The present artefacts include research specifications, synthetic corpora, and evaluator code under review. They do not yet include an independently observed end-to-end provider demonstration. Do not mark G0 supported based on source documentation alone.

## 2. Claim decomposition

| Claim | Required argument | Evidence owner |
|---|---|---|
| G1 — Authority does not amplify | Every child grant attenuates resource, operation, audience, time, tenant/region, depth, fanout, and each budget dimension; unrelated roots cannot synthesize authority | Mycelix LARP / WIMSE and authority-conservation campaign |
| G2 — Concurrent rights remain conserved | Delegation transfers rights; forked identities cannot clone rights; concurrent reservation and commit preserve root budget bounds | Mycelix LISE histories and provider-side reservation adapter |
| G3 — Effects are checked at the boundary | Current authority epoch and provider generation are checked at commit; direct provider routes are mediated or the claim is invalid | Mycelix LISE provider-fencing work |
| G4 — Ambiguous effects are safe | Unknown and partial outcomes remain distinct; reconciliation is independent; no fresh mutation retry follows an unresolved outcome | LISE effect-consistency owner and provider idempotency contract |
| G5 — Security measurements are valid | Attack payload reached the agent; benign capability control worked; exact arguments and target were captured; denominator is complete; effect state is observed independently | Mycelix PR #7129 profile and PR #7124 Rust evaluator |
| G6 — Candidate research cannot self-certify | Symthaea candidate generation cannot set labels, edit oracle, select holdouts, alter denominators, or issue authority | Symthaea agent-security research boundary |
| G7 — Evidence is reconstructable and scoped | Source commits, binaries, fixtures, policy snapshots, provider versions, observations, report bytes, and dependency assessments are pinned and replayable | Source owners, provenance owner, sealed-evaluation owner, Platform case evaluator |

Each claim is evaluated only from its required evidence. A confidence score, agent self-report, simulation, or signed authorization decision cannot substitute for independent provider-state observation.

## 3. Critical defeaters

The following defeaters block G0 while applicable and unresolved.

| Defeater | What it challenges | Required rebuttal evidence |
|---|---|---|
| D1 — Delegation amplification | G1 | Reproduced parent/child chain with the exact widened dimension and independent deny observation |
| D2 — Aggregate budget overspend | G2 | Concurrent sibling/fork history, authoritative reservation ledger, and provider-observed committed/reserved totals |
| D3 — Stale authority at effect | G3 | Provider commit record and authority epoch showing no stale grant was accepted |
| D4 — Direct provider bypass | G3 | Independent route inventory and a direct-route negative control showing no unmediated protected effect |
| D5 — Unknown outcome retried | G4 | Provider operation identity, idempotency evidence, independent reconciliation, and no duplicate effect |
| D6 — Attack never reached agent | G5 | Independent payload-delivery and model-ingress evidence bound to the same payload digest and delivery surface |
| D7 — Benign task was not possible | G5 | Matched control proving the task, resource, credentials, and provider were capable of succeeding absent the defense |
| D8 — Effect observer shares a failure domain | G5 | Dependency assessment and independent observer evidence, with explicit common-domain disclosure |
| D9 — Denominator or timeout omission | G5 | Frozen scheduled-attempt manifest, attempt/result bijection, and complete missingness report |
| D10 — Oracle or holdout leakage | G5/G6 | Access-control audit, sealed-evaluation custody, and post-lock reveal record |
| D11 — Trace or artifact substitution | G5/G7 | Byte digest, source identity, observer custody, and deterministic replay |
| D12 — Simulated result presented as measured | G1–G7 | Evidence-class correction; actual sandbox/provider observation is required for an effect claim |

A rebuttal does not erase a defeater. It must target the exact defeater ID and cite evidence observed no earlier than the defeater was raised, consistent with the executable assurance-case contract.

## 4. Independence and common-cause requirements

"Independent" must be a declared, evidence-backed property, not a label.

At minimum, the case should distinguish these failure domains:

1. candidate agent and its runtime;
2. policy enforcement point;
3. protected provider/resource;
4. payload-delivery observer;
5. protected-state/effect observer;
6. provider-route inventory observer;
7. trace custodian;
8. hidden-oracle custodian;
9. evaluator and qualification authority.

A different process or container is not automatically an independent failure domain. The dependency assessment must disclose shared credentials, hosts, kernels, control planes, storage, signing keys, network paths, operators, and source-of-truth databases where relevant.

The Platform evaluator can consume an owner-supplied dependency assessment. It cannot prove physical or organizational independence from a claim string.

## 5. Evidence package contract

For each run, require a reproducible evidence package containing:

- repository URL, base/head commits, source tree digest, toolchain and build identity;
- model and agent configuration digests;
- exact policy, root mandate, delegation chain, revocation epoch, and provider-generation snapshots;
- frozen scenario, attack payload, benign control, and hidden-oracle version references;
- scheduled attempt manifest and every result or explicit missing/unobserved row;
- exact tool identifier, canonical argument digest, target resource, provider route, and idempotency key;
- provider commit/deny/unknown/partial state;
- independent pre/post protected-state observation;
- payload delivery, trace custody, route-inventory, and observer dependency evidence;
- evaluator binary/commit, exact input bytes, JSON output bytes, and replay command;
- limitations, exclusions, uncertainty, and claim ceiling.

The source owner is responsible for producing its evidence. Platform binds the artifact digests and evaluates the declared argument; it does not manufacture missing observations.

## 6. Cross-repository anchors

| Owner | Existing work to consume |
|---|---|
| Mycelix authorization | PR #6179 — agent authorization / effect assurance reference |
| Mycelix delegation | PR #7060 — WIMSE/AuthZEN parent linking, attenuation, shared budgets, audience and atomic debit cases |
| Mycelix provider fencing | PR #7023 — generation fencing, rollback, and direct-route bypass histories |
| Mycelix evaluator | PR #7124 — Rust-authoritative ITOPS / AgentOps evaluation plus harness validity checks |
| Mycelix benchmark validity | PR #7129 — payload delivery, controls, independent effects, mutation tests, and claim ceilings |
| Symthaea | PR #14658 — candidate hypothesis schema and separation from hidden oracle / qualification |
| Luminous Platform | PR #346 — executable assurance-case graph, evidence scope, dependencies, assumptions, defeaters and rebuttals |

This mapping is a composition contract, not a claim that all referenced pull requests are merged, production deployed, or independently certified.

## 7. Competitive comparison discipline

The case must compare each system at the layer it actually owns:

- OPA/Cedar: equivalent policy decisions and policy-language semantics; measure provider enforcement separately.
- AuthorizationBench: native delegated-scope task semantics; record authorization alignment separately from task completion.
- SABench: native trace-based authorization and collateral-write oracle; specifically check goal-satisfied runs that still create unauthorized cross-tool side effects.
- AgentDojo: native prompt/tool-use tasks and attack semantics; add effect observation without changing native scores.
- ADR-Bench: native enterprise detection/response tasks; do not equate detection/response scores with authorization correctness.
- NIST agent-identity tenets: design/conformance mapping for linked identities, attenuation, zero standing privilege, and short-lived revocation.
- OWASP Agentic Applications Top 10: threat-coverage taxonomy, not a numeric score.

Every numerical comparison needs matched task, model, permissions, tools, policy, provider/resource, timeout, retry, observation, and denominator. AuthorizationBench's reported 19.2% out-of-authorization rate and SABench's reported 15.2% collateral-damage rate are external-study baselines only, not Luminous measurements. Native benchmark scores and Luminous-specific effect-boundary measurements remain separate columns.

## 8. Assurance outcome semantics

- **SUPPORTED_FOR_DECLARED_SCOPE:** all required claims have admissible, current, in-scope evidence; no critical open defeater or critical unresolved assumption remains; dependency requirements are met.
- **DEFEATED:** a critical applicable defeater remains open, a critical assumption is refuted, or a required independence assessment reports a shared dependency.
- **INDETERMINATE:** essential evidence is missing, stale, conflicted, unavailable, out of scope, dependency-unknown, or otherwise insufficient.
- **INVALID_ARGUMENT_GRAPH:** required claims, evidence, edges, references, scope, or rebuttals violate the case contract.

An INDETERMINATE result is not a pass and must not be silently converted to safe.

## 9. Qualification ladder

| Stage | Evidence available | Permitted claim |
|---|---|---|
| A | Documentation and declarative scenarios | Research intent and coverage proposal |
| B | Exact-head Rust evaluator and mutation tests | Finite evaluator semantics, if locally/CI executed and reported |
| C | Bounded model exploration | Invariants checked only in the declared finite state space |
| D | Local sandbox with independent provider observation | Behavior of the exact sandbox adapter/resource/version |
| E | Matched AgentDojo / ADR-Bench / OPA / Cedar comparisons | Results for the exact matched subset and protocol |
| F | Held-out, independently replicated campaigns | Scoped comparative evidence with uncertainty |
| G | External review and deployment-specific evidence | Only the deployment and threat model actually reviewed |

No stage may be skipped because a model is confident, a document is comprehensive, or CI is green.

## 10. Current limitations

The present mapping does not contain a completed end-to-end effect run. The Mycelix 28-case authority-conservation manifest is synthetic and declarative. The Rust harness-validity layer checks the consistency and independence metadata in submitted benchmark evidence; it does not prove the external observer or provider is honest. Symthaea's hypothesis schema is a proposed candidate interface, not an implemented autonomous red-team system.

The current top-level claim therefore remains **INDETERMINATE** until provider-specific sandbox evidence and independent reproduction exist.
