#!/usr/bin/env python3
"""Validate synthetic LIF read-only workbench fixtures (stdlib only)."""
import json, sys
from pathlib import Path

VALID_INTERPRETATION = {"resolved", "partially_resolved", "unresolved"}
VALID_EFFECT = {"none", "proposed", "prepared", "attempted", "dispatched", "acknowledged", "observed", "partial", "unknown", "reconciled"}
VALID_DISPOSITION = {"retain_with_witness", "revalidate", "invalidate", "supersede", "unresolved", "clarify", "preserve_dissent", "hold_and_reconcile"}
FORBIDDEN = {"global_confidence", "trust_score", "readiness_score", "safety_score", "composite_score", "can_execute", "execute_action", "authorization_token"}

def validate(data):
    errors = []
    if data.get("profile") != "LIF-INTERACTION-EPISODE-0.1": errors.append("invalid profile")
    if data.get("read_only") is not True: errors.append("read_only must be true")
    if data.get("actions_enabled") is not False: errors.append("actions_enabled must be false")
    eps = data.get("episodes")
    if not isinstance(eps, list) or not eps: return errors + ["episodes must be a non-empty list"]
    seen = set()
    for i, ep in enumerate(eps):
        where = f"episodes[{i}]"
        eid = ep.get("episode_id")
        if not eid or eid in seen: errors.append(f"{where}: missing/duplicate episode_id")
        seen.add(eid)
        sources = ep.get("owner_sources")
        if not isinstance(sources, list) or not sources: errors.append(f"{where}: owner_sources required")
        source_ids = set()
        for src in sources or []:
            rid = src.get("ref_id")
            if not rid or rid in source_ids: errors.append(f"{where}: missing/duplicate source ref_id")
            source_ids.add(rid)
            for key in ("owner", "repository", "commit", "url", "role"):
                if not src.get(key): errors.append(f"{where}: source {rid} missing {key}")
        local_ids = {x.get("ref_id") for x in ep.get("local_evidence", [])}
        known = source_ids | local_ids
        intent = ep.get("intent", {})
        if intent.get("interpretation_state") not in VALID_INTERPRETATION: errors.append(f"{where}: invalid interpretation state")
        if intent.get("unresolved_referents") and intent.get("interpretation_state") != "unresolved": errors.append(f"{where}: unresolved referents must remain unresolved")
        for claim in ep.get("claims", []):
            if claim.get("disposition") not in VALID_DISPOSITION: errors.append(f"{where}: invalid claim disposition")
            if not claim.get("claim_id") or not claim.get("proposition"): errors.append(f"{where}: claim identity/proposition required")
            for ref in claim.get("source_refs", []):
                if ref not in known: errors.append(f"{where}: unresolved claim source ref {ref}")
            if claim.get("disposition") == "hold_and_reconcile" and ep.get("effect_state", {}).get("status") != "unknown":
                errors.append(f"{where}: hold_and_reconcile requires unknown effect")
        effect = ep.get("effect_state", {})
        if effect.get("status") not in VALID_EFFECT: errors.append(f"{where}: invalid effect status")
        nxt = ep.get("next_interaction", {})
        if nxt.get("permitted_in_workbench") is not False: errors.append(f"{where}: workbench must not execute next interaction")
        if effect.get("status") == "unknown" and nxt.get("kind") not in {"reconciliation", "human_review", "abstain_or_hold"}:
            errors.append(f"{where}: unknown effect requires reconciliation/review/hold")
        def scan(v, path):
            if isinstance(v, dict):
                for k, child in v.items():
                    if k.lower() in FORBIDDEN: errors.append(f"{where}: forbidden field {path}.{k}")
                    scan(child, f"{path}.{k}")
            elif isinstance(v, list):
                for j, child in enumerate(v): scan(child, f"{path}[{j}]")
        scan(ep, where)
    return errors

def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "fixtures/episodes.json"
    errors = validate(json.loads(path.read_text(encoding="utf-8")))
    if errors:
        print("\n".join("FAIL: " + x for x in errors), file=sys.stderr)
        return 1
    print(f"LIF_FIXTURE_VALIDATION_PASS episodes={len(json.loads(path.read_text())['episodes'])}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
