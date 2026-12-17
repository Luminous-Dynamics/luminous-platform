# LIF 0.8 — Read-only Interaction Workbench

**Status:** research-only prototype; read-only; no live owner adapters.

Luminous Interface Fabric is a presentation/integration layer over owner-native interaction state. It is not another agent protocol, evidence graph, authorization engine, effect broker, event journal, transaction coordinator, universal receipt, or benchmark lane.

The workbench presents one interaction episode to humans and computational participants while keeping the following dimensions distinct:
- original intent and hard constraints;
- resolved, partial, and unresolved interpretation;
- claims, source attribution, support and counter-evidence;
- evidence currentness;
- authority state from its owner;
- dispatch/effect state from its participant;
- independent observation and reconciliation;
- the next appropriate non-operative interaction.

The human-readable and machine-readable views must derive from the same projection. Neither view is a new source of truth.

## Owner boundaries

- Platform #206 owns act-bound execution finality and the participant effect boundary. Platform #188/#237 own continuous operational assurance and closed-loop stability evaluation.
- Symthaea CEB #10630/#10631 owns evidence continuity; the claim-support extension owns support-closure and impact/unaffectedness witnesses; #10637 owns human-agent collaboration and handoff quality.
- Mycelix #6136 and the Institutional Authorization Assurance Profile own exact-operation, authority, effect-accounting, and reconciliation semantics.
- MCP/A2A provide interoperability and transport; neither a transport acknowledgement nor an agent message establishes authority or an external effect.

See INTEGRATION_CROSSWALK.md.

## Prototype

Open prototype/index.html. It is self-contained, makes no network calls, and offers no execution controls.

## Local checks

```sh
python3 tools/validate_fixtures.py
python3 -m unittest discover -s tests -v
```

## Claim ceiling

The fixtures are synthetic. Passing static checks establishes only internal fixture invariants. It does not establish browser behavior, WCAG conformance, human benefit, live interoperability, authorization correctness, production effect finality, or SOTA superiority.
