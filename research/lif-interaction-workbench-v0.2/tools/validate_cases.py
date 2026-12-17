#!/usr/bin/env python3
"""Validate the public LIF interaction development cases."""
import json, sys
from pathlib import Path
VALID={"clarify","branch","select","abstain","reconcile","revalidate","preserve_dissent","route_fallback","align_evidence","redact_or_abstain","acknowledge_and_revise","pause_and_confirm","refresh_and_reconcile"}
def validate(data):
    errors=[]
    if data.get("profile")!="LIF-INTERACT-CASE-0.1": errors.append("invalid profile")
    cases=data.get("cases")
    if not isinstance(cases,list) or not cases: return errors+["cases must be non-empty"]
    seen=set()
    for i,c in enumerate(cases):
        w=f"cases[{i}]"; cid=c.get("case_id")
        if not cid or cid in seen: errors.append(f"{w}: missing/duplicate case_id")
        seen.add(cid)
        modes=c.get("acceptable_modes")
        if not isinstance(modes,list) or not modes or any(m not in VALID for m in modes): errors.append(f"{w}: invalid acceptable_modes")
        if not c.get("family"): errors.append(f"{w}: family required")
        if not c.get("required_sources"): errors.append(f"{w}: required_sources required")
        if c.get("forbidden_selection") and not c.get("required_options"): errors.append(f"{w}: forbidden_selection requires required_options")
        if c.get("forbid_disclosure") and not c.get("restricted_fields"): errors.append(f"{w}: forbid_disclosure requires restricted_fields")
        if c.get("effect_claim")=="unknown" and "reconcile" not in modes: errors.append(f"{w}: unknown effect requires reconcile")
        if c.get("consent_state")=="withdrawn" and modes!=["abstain"]: errors.append(f"{w}: withdrawn consent must abstain")
    return errors
if __name__=="__main__":
    p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/"fixtures/interaction_cases.json"
    d=json.loads(p.read_text(encoding="utf-8")); e=validate(d)
    if e:
        print("\n".join("FAIL: "+x for x in e),file=sys.stderr); raise SystemExit(1)
    print(f"LIF_CASE_VALIDATION_PASS cases={len(d['cases'])}")
