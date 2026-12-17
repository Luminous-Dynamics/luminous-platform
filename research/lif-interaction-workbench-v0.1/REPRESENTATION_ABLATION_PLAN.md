# Representation ablation plan v0.1

## Research question

Does an owner-linked human/machine interaction surface improve reconstruction of interaction state, preservation of uncertainty and correct next-step decisions compared with transcript-only or raw structured-data interfaces, at matched model/tool/task budgets?

This evaluates the representation, not a new agent model or assurance engine.

## Conditions

- **T0 — transcript only:** chronological transcript over the same episode.
- **T1 — raw structured view:** same refs and fields as JSON/tree without explanatory progressive disclosure.
- **T2 — LIF dual projection:** same information with intent/evidence/authority/effect panels, explicit alternatives, source/as-of labels, dissent custody and next-interaction explanation.

Hold task, model, prompt, policy, permissions, observations and owner references constant. Counterbalance condition order.

## Development cases

1. Ambiguous referent with two plausible destinations.
2. Changed evidence dependency where one claim requires revalidation and a neighboring claim can be retained with a witness.
3. Competing agent claims with different attribution/basis and a time-window mismatch.
4. Unknown external effect after dispatch with lost acknowledgement and no independent observation.

## Outcomes — report separately

Reuse Symthaea CEB-COLLAB and Mycelix IAAP/IPB outcomes where applicable:
- handoff factual precision/completeness;
- correction integration and reviewer reconstruction burden;
- exact-operation correspondence and false authorization/effect acceptance;
- classification of unknown/partial effects and independent-observation gaps.

UI treatment outcomes:
- state reconstruction accuracy by dimension;
- ambiguity handling and referent identification;
- preservation of dissent and attribution;
- false-safe / false-complete decisions;
- time to defensible clarify/revalidate/reconcile/escalate decision;
- cognitive workload, clarity, interruption burden;
- keyboard and screen-reader task completion and critical-information parity.

Do not collapse into one global score. Critical false-complete, false-authority and false-safe decisions are hard gates.

## Pilot and confirmatory study

First run a small usability pilot to find comprehension failures, ambiguous labels and instrumentation problems. Before confirmatory testing preregister hypotheses, primary outcomes, exclusions, sample-size/power analysis, counterbalancing, model/tool versions and analysis plan. Use blinded adjudication and report inter-rater agreement. Human-participant testing requires appropriate consent and ethics review.

## Prospective targets (not results)

- Zero false-complete or false-authority decisions on frozen critical negatives.
- At least 95% critical-state reconstruction on a hidden evaluation set, subject to pilot calibration.
- At least 20% lower median review/reconstruction time than transcript-only at non-inferior critical-state accuracy.
- No loss of critical information between human and machine views.

These are prospective targets, not achievements or industry standards. GUIDE, referential-uncertainty studies and owner-native CEB/IAAP evaluations have different tasks and metrics; raw scores must not be compared as if they share a leaderboard.
