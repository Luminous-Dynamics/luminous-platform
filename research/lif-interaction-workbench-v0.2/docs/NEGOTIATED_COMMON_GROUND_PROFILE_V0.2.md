# Negotiated Common-Ground Presentation Profile v0.2

**Status:** presentation contract, not a new wire protocol, universal task schema, authority record, evidence graph, receipt or memory store.

## Purpose

A multi-participant interaction must not be represented as if all participants have identical observations, beliefs, constraints, preferences, sensory channels or authority. LIF presents owner-native facts and exposes where common ground is established, partial, contested, stale or absent.

LIF owns presentation and comparison of participant views. Existing owners remain responsible for evidence validity, authorization, consent, effect finality and task-specific contracts.

## Negotiation dispositions

The workbench may render the following owner-supplied or locally simulated dispositions:

- `clarify`: one or more referents or constraints are unresolved; show the smallest useful question.
- `branch`: more than one option remains valid and no participant has selected one; preserve the full admissible set.
- `propose`: present a candidate for review; it is neither selected nor authorized.
- `select`: display an identified participant's explicit selection, bound to its scope and source.
- `veto`: display an explicit excluded option; do not reintroduce it as admissible.
- `abstain`: no safe or valid response is available under the current contract.
- `preserve_dissent`: display conflicting claims separately with attribution and evidence windows.
- `revalidate`: a claim or reference may be reusable only after a targeted evidence check.
- `reconcile`: an attempted external operation has an unknown or partial outcome; consult participant-owned effect state.

A valid alternative is not necessarily selected. Selection is not authority. A UI simulation is not a durable consent record.

## Referential uncertainty

For each ambiguous reference, present the original expression, candidate referents and their supporting evidence, the unresolved discriminator, the consequence of choosing incorrectly, and the smallest clarifying question.

Do not infer referential uncertainty solely from model token probabilities or generic confidence. Safety-, privacy- or authority-relevant references must not be resolved by guessing.

## Common-ground state

Distinguish `observed`, `reported`, `inferred`, `selected`, `acknowledged`, `jointly_grounded`, `contested`, `stale` and `unknown`.

The UI must not upgrade observed to verified, acknowledged to agreed, or multiple reports to independent corroboration.

## Constraints and preferences

Render hard constraints, soft preferences, explicit selection, veto, unresolved preference and scoped consent/withdrawal separately. A preference cannot override a hard constraint or veto. A valid proposal is not accepted merely because it is valid.

## Participant-specific views

Each view is a projection of the same owner-linked episode. Ordering, modality, density and explanatory vocabulary may vary according to declared participant capabilities and accessibility needs. Critical constraints, vetoes, uncertainty, attribution and effect state must remain available in an accessible equivalent.

Profiles are declarative. Do not infer personhood, consciousness, understanding, consent or authority from the participant's name, modality or agent type.

## Modality routing

Select channels only from declared supported channels and task constraints. Candidate channels include text, speech, visual/spatial, haptic and structured machine data. Preserve a text/structured equivalent for critical information and provide a declared fallback when a channel is unavailable.

Modality selection is not a trust or authority decision. Do not infer consent from gaze, gesture, biometrics or sensor data unless a qualified domain owner defines that meaning.

## Correction and interruption

A new correction can supersede the current interpretation. Show which prior propositions are affected and which remain unaffected according to their owner. Do not silently continue a proposal after a material correction or precondition change.

## Privacy and visibility

Omit fields only when an owner supplies the relevant disclosure state. Display that a field is withheld, the owner reference and the consequence for the current decision, where disclosure of that status is itself permitted. Missing does not mean absent, denied or safe to disclose.

## Local simulation boundary

Prototype controls may simulate a local choice or view switch. They do not change owner records, consent, authority or external effects. No control invokes an external tool.