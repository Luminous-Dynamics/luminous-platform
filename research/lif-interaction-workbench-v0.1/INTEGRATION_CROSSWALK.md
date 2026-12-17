# LIF owner integration crosswalk v0.1

LIF is a consumer/presenter of owner-native state. It must not reimplement these owners.

| Owner | Owns | LIF may display | LIF must not do |
|---|---|---|---|
| Platform #206 | Exact Candidate Act, participant effect boundary, one-use act handle, atomic participant effect | Native stage/effect refs and status | Issue handles, authorize operations, add a broker or journal |
| Platform #188/#237 | Continuous operations, faults, action/participant records, service observations and stability metrics | Episode references and owner-provided recovery state | Create competing OpsBench or infer evaluator truth |
| Symthaea CEB #10630/#10631 | Evidence continuity and retain/revalidate/invalidate/supersede/unresolved dispositions | Claim status, source revisions, impact/unaffectedness refs | Add another evidence graph, receipt, scheduler or metric lane |
| Symthaea claim-support extension / PR #11063 | Minimum-sufficient support closure, impact, unaffectedness and closure-gap witnesses | Owner-native closure refs | Infer non-impact from path disjointness |
| Symthaea CEB-COLLAB #10637 | Process adherence, authority-bounded action, handoff quality, correction integration and situational awareness | Human handoff context and reviewer cues | Duplicate its collaboration system or metrics |
| Mycelix #6136 / IAAP | Constitutional-epoch authority, exact operation, revocation/delegation, effect accounting and reconciliation | Authority/effect maturity and owner refs | Create a policy engine, authority ledger, idempotency service or universal receipt |
| MCP / A2A | Tool/context and agent-to-agent transport | Transport identity and task reference when supplied | Treat transport ACK as authorization or effect observation |

## Exact public source snapshots reviewed

- Platform main: 8b9f7bc2eeb1c9cea5da798b4e6994c2fac87332 (2026-11-28).
- Symthaea main: aeca088ea69ec4daf3fe372ba275c09cbcc33d89 (2026-11-28).
- Mycelix main: b5d1dc5d6f2c24b519ccdca65daadbf086a5dc08 (2026-12-16).

The private Luminous-Dynamics monorepo was not used.

**Composition rule:** LIF renders references; owners adjudicate state. Missing, stale, unavailable, unsupported and contradictory states remain visible.
