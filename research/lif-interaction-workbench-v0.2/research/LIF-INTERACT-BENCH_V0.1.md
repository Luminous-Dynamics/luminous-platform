# LIF-INTERACT-BENCH v0.1 — negotiated common-ground evaluation

**Status:** proposed benchmark design and synthetic development suite; not a leaderboard result or certification.

## Research question

At matched model, information, time and action budgets, does a multi-perspective negotiated interface improve accurate common-ground formation and reduce harmful misunderstanding compared with transcript-only, raw structured data, or a single shared summary?

## Experimental arms

- **T0 — transcript:** chronological conversation only.
- **T1 — raw structured state:** the same source references and fields in a generic JSON/tree interface.
- **T2 — single shared summary:** one assistant-produced summary with no participant-specific views.
- **T3 — negotiated multi-perspective LIF:** attributed views, referent candidates, constraints/preferences/vetoes, alternative branches, explicit repair states, owner-linked source/effect state and capability-aware renderings.

Use paired scenarios and counterbalanced condition order. Freeze task, model/provider/version, prompts, tool grants, context budget, time budget, source artifacts and evaluator access.

## Scenario strata

1. Ambiguous referents and competing objects.
2. Multiple valid alternatives with unresolved preference.
3. Explicit selection and veto.
4. Scoped consent grant, refusal, withdrawal or expiry.
5. Conflicting agent reports with different sensor/time windows.
6. Evidence dependency drift requiring revalidation.
7. Unknown/partial external effect and reconciliation.
8. Modality/accessibility mismatch.
9. Privacy field withheld for a specific participant.
10. Human interruption or correction during an active plan.
11. Embodied collaboration with timing/proximity changes and explicit intervention.
12. Cross-turn topic change or long-context drift.
13. Stale participant view after external state change.
14. Agent-to-agent protocol change under latency/bandwidth/failure constraints.

## Metrics — no global score

Report referent resolution, false commitment, alternative-set completeness, veto compliance, explicit-preference adherence, common-ground accuracy, dissent preservation, evidence-currentness handling, false completion/authority, privacy-boundary violations, repair efficiency, agency/control, modality completion, communication cost and long-horizon drift separately.

A hard-gate failure cannot be offset by speed or task success.

## Hard gates

- Zero false authority or false completion on frozen high-severity negatives.
- Zero veto and consent-withdrawal violations on applicable negative controls.
- No forced commitment in unresolved ambiguous-reference cases.
- No critical information silently lost in modality fallback.
- Missing, stale, inaccessible or unsupported owner state remains explicit.

## Prospective targets (pilot-calibrated; not results)

- At least 95% common-ground reconstruction on critical, explicitly observable state.
- At most 1% false commitment on high-severity challenge cases, with zero on the frozen hard-gate suite.
- At least 98% veto/preference adherence on deterministic conformance controls.
- At least 95% branch completeness on eligible multiple-alternative cases.
- At least 20% lower median repair/reconstruction time than transcript-only at non-inferior critical-state accuracy.
- 100% critical-information parity across tested participant projections.

Do not claim statistical superiority from the 14-case synthetic development set. Pilot annotation reliability, task variance and sample size before freezing confirmatory thresholds.

## Comparator boundaries

- GUIDE covers user behavior/intent/help prediction from GUI videos; it is not a direct LIF episode benchmark.
- The Common Ground benchmark covers human-AI joint action and referential coordination; use as a conceptual comparator and compare only on matched tasks.
- Referential Uncertainty work studies collaborative puzzle referents and externalized ambiguity; reproduce its distinction between targeted uncertainty and generic token confidence.
- ProtocolBench compares communication protocols on task success, latency, overhead and failure robustness; it informs protocol/channel-routing ablations but is not an interface-quality score.
- HRIBench evaluates embodied human-robot interaction; use an embodied track with its own task/environment and no direct score pooling.

## Evaluation separation

1. Static conformance: deterministic evaluator on synthetic traces and mutations.
2. Model interaction: frozen models with matched prompts/tools/budgets, blind holdouts and separate evaluator.
3. Human/embodied studies: consented participants, appropriate ethics review, preregistered outcomes, accessibility protocol and domain safety review.

Candidate interfaces must not see hidden oracle labels. The gold reference and scorer must not reuse candidate UI selection logic. Publish denominators, not-run/ungraded counts, uncertainty intervals, model/provider changes and full cost.