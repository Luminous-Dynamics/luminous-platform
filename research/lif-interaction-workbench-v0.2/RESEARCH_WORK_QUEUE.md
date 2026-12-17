# LIF research work queue — after 0.9

## Ready without runners

1. **COMMON-GROUND-DIFF-001:** implement proposition-level participant-difference panels for referent/scope/time/source/epistemic differences. Compare against single-summary and raw-transcript baselines on synthetic cases.
2. **NEGOTIATION-CONFORMANCE-002:** extend the scorer with scoped preferences, simultaneous vetoes, consent expiry/withdrawal, correction after local preview and alternatives changing after new evidence.
3. **OWNER-READ-ADAPTER-001:** design read-only adapters for Symthaea CEB, Mycelix IAAP/IPB and Platform Saga/participant references. Preserve owner IDs, as-of time, currentness and unsupported fields; add no competing state store.
4. **MODALITY-ROUTING-ABLATION-001:** compare text, visual, structured and declared embodied channels on identical tasks and information budgets. Report success, repair time, bytes, latency and accessibility separately.
5. **LONG-HORIZON-DRIFT-001:** evaluate interruptions, topic switches, corrections, session restarts and stale views over multiple turns.

## Requires human/embodied evaluation

6. **HUMAN-COMMON-GROUND-PILOT:** consented human-AI and human-human dyads; measure independently elicited beliefs, repair turns, review time, agency, trust calibration and workload.
7. **ACCESSIBILITY-QUAL-001:** keyboard, screen reader, zoom/reflow, captions/transcripts, alternative input/output and critical-information parity. Do not claim WCAG conformance before manual tests.
8. **HRI-INTEROP-001:** simulation-first embodied coordination with interruption/intruder cases; physical trials only after domain safety review.

## SOTA qualification path

- Reproduce the relevant GUIDE and Common Ground task families before comparison claims.
- Use Referential Uncertainty as a direct test of targeted ambiguity communication.
- Reuse ProtocolBench dimensions: task success, latency, bytes/messages and failure robustness.
- Use HRIBench only for a separately defined embodied track; never pool it with desktop or human-comprehension scores.
- Preregister, blind the oracle, counterbalance model order and report intervals and cost.
- Keep critical failures as hard gates; do not create a compensatory score.