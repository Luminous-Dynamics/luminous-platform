# LIF 0.9 — Negotiated Common Ground

**Status:** research prototype; local-only interaction simulation; no live owner adapters.

LIF 0.9 advances the 0.8 read-only workbench from a static shared projection toward **negotiated common ground**. It presents participant-specific interpretations, exposes targeted referential uncertainty, preserves acceptable alternatives, selection and veto, and routes interaction through declared participant capabilities.

## Core contribution

- Attributed participant views instead of one synthesized summary.
- Candidate referents and the missing discriminator instead of generic model confidence.
- Distinct valid alternatives, explicit selection, veto, unresolved preference, consent state and abstention.
- Capability-aware multimodal rendering with critical-information parity.
- Correction, interruption, acknowledgment and repair as part of the interaction state.
- Separate outcome vectors and hard gates; no global score.

## Owner boundaries

LIF is a presentation and evaluation layer, not an interaction wire protocol, memory system, identity service, consent ledger, evidence graph, policy engine, authorization system, execution broker, transaction coordinator or universal receipt.

Reuse Symthaea CEB-COLLAB/CONTINUITY and negotiated-response research; Mycelix IAAP/IPB finality; Platform participant-effect and OpsBench contracts. See the owner crosswalk in the v0.1 package and the new profile below.

## Development assets

- `NEGOTIATED_COMMON_GROUND_PROFILE_V0.2.md` — presentation contract.
- `PARTICIPANT_VIEW_PROFILES_V0.1.md` — declared channel and projection constraints.
- `LIF-INTERACT-BENCH_V0.1.md` — proposed matched evaluation.
- `STATE_OF_ART_2026-12-17.md` — literature and comparator review.
- `fixtures/interaction_cases.json` — 14 public synthetic cases, not a sealed set.
- `tools/evaluate_interactions.py` — deterministic conformance scorer.
- `tools/validate_cases.py` — case-bank validator.
- `tests/test_interactions.py` — 15 negative-control and unit tests.
- `prototype/index.html` — self-contained local-only demonstration.

## Run

```sh
python3 tools/validate_cases.py
python3 -m unittest discover -s tests -v
python3 tools/evaluate_interactions.py
```

## Claim ceiling

All current cases and example responses are synthetic development fixtures. They do not establish human benefit, agent performance, accessibility conformance, live interoperability, physical robot safety, authority correctness or SOTA superiority.