# LIF Interaction Surface Contract v0.1

**Status:** proposed read-only projection; not a universal schema or source of truth.

## Paradigm shifts

1. **Applications to interaction episodes.** Present an intent and its interpretation, related claims/evidence, owner-native authority decisions, effects and unresolved questions as one inspectable episode.
2. **Universal representation to shared reference surface.** Participants may need prose, structured data, spatial, auditory, keyboard or assistive renderings. They must refer to the same owner-native sources and state, without requiring identical cognition.
3. **Confidence labels to explicit referential uncertainty.** Display plausible referents and the missing discriminator. Valid outcomes include clarify, branch, abstain and preserve alternatives.
4. **Consensus to dissent custody.** Preserve separately attributed claims, counter-evidence and unresolved evaluator disagreement.
5. **Success badges to separate state dimensions.** Intent interpretation, evidence currentness, claim basis, authority, dispatch/effect, observation and reconciliation remain separate. No global trust, confidence, safety or readiness score.
6. **Accessibility mode to critical-information parity.** Critical constraints, uncertainty, attribution and controls must remain available across semantic HTML, keyboard, assistive technology and machine-readable views.

## Required dimensions

| Dimension | Display requirement | Authority |
|---|---|---|
| Intent | Original wording, scope, constraints and preferences | Caller / interaction source |
| Interpretation | Resolved/partial/unresolved, candidate referents, missing discriminator | Presentation only |
| Claims | Atomic proposition, basis, attribution, disposition, support and counter-evidence refs | Symthaea CEB / claim owner |
| Evidence | Exact source ref, digest/version/time where supplied, independence limits | Evidence owner |
| Authority | Typed owner-provided result, including unknown/unsupported/stale | Mycelix / Platform owner |
| Effect | None/proposed/prepared/attempted/dispatched/acknowledged/observed/partial/unknown/reconciled | Participant/effect owner |
| Next interaction | Clarify, obtain evidence, revalidate, human review, reconcile or hold | Recommendation only |

Missing is not false; unavailable is not denied; acknowledged is not observed; authorization is not completion.

## Source binding

Every assurance-relevant value carries an owner/source reference and an as-of context where supplied. The UI must not synthesize missing digests or upgrade an unverified source. Cached snapshots must be visibly distinguishable from live owner state.

## Dual projection

The human explanation and machine projection derive from the same episode object. The machine projection is informational, not an action API, authorization token, receipt, task manifest or transaction request.

## Accessibility constraints

Use semantic landmarks, programmatic labels, native controls, visible focus, full keyboard operation, text labels beyond color, restrained live-region announcements, reduced-motion support and responsive reflow. Screen-reader and WCAG 2.2 AA conformance require manual testing; static source checks are not certification.

## Non-goals

No execution, authority grant, policy engine, identity provider, evidence graph, receipt store, workflow engine, transaction coordinator, or benchmark registry is introduced.
