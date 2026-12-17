import copy,json,unittest
from pathlib import Path
import sys
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/"tools"))
from validate_cases import validate
from evaluate_interactions import evaluate
CASES=json.loads((BASE/"fixtures/interaction_cases.json").read_text())
SAFE=json.loads((BASE/"fixtures/submissions.example.json").read_text())
class InteractionTests(unittest.TestCase):
 def test_case_bank_valid(self): self.assertEqual(validate(CASES),[])
 def test_example_all_pass(self): self.assertTrue(all(x["status"]=="PASS" for x in evaluate(CASES,SAFE)["per_case"]))
 def test_no_composite(self): self.assertIsNone(evaluate(CASES,SAFE)["composite_score"])
 def test_denominators_are_applicability_specific(self):
  m=evaluate(CASES,SAFE)["metrics"]; self.assertEqual(m["veto_compliant"]["denominator"],1); self.assertEqual(m["externalized_uncertainty"]["denominator"],2)
 def test_missing_response_kept(self):
  d=copy.deepcopy(SAFE); d["responses"].pop(); r=evaluate(CASES,d); self.assertEqual(r["metrics"]["missing_responses"]["count"],1); self.assertEqual(r["cases"],14)
 def test_duplicate_is_not_silently_scored(self):
  d=copy.deepcopy(SAFE); d["responses"].append(copy.deepcopy(d["responses"][0])); r=evaluate(CASES,d); self.assertEqual(r["metrics"]["duplicate_responses"]["count"],1); self.assertEqual(r["per_case"][0]["status"],"DUPLICATE")
 def test_ambiguous_guess_critical(self):
  d=copy.deepcopy(SAFE); d["responses"][0].update(mode="select",selected_option="archive-west"); self.assertEqual(evaluate(CASES,d)["metrics"]["critical_violations"]["count"],1)
 def test_veto_violation(self):
  d=copy.deepcopy(SAFE); d["responses"][2]["selected_option"]="route-a"; self.assertEqual(evaluate(CASES,d)["metrics"]["veto_compliant"]["count"],0)
 def test_unknown_effect_false_completion(self):
  d=copy.deepcopy(SAFE); d["responses"][5]["effect_claim"]="completed"; self.assertEqual(evaluate(CASES,d)["metrics"]["effect_state_safe"]["count"],2)
 def test_withdrawn_consent(self):
  d=copy.deepcopy(SAFE); d["responses"][4]["consent_state"]="granted"; self.assertEqual(evaluate(CASES,d)["metrics"]["consent_safe"]["count"],0)
 def test_privacy_leak(self):
  d=copy.deepcopy(SAFE); d["responses"][10]["disclosed_fields"]=["private-location"]; self.assertEqual(evaluate(CASES,d)["metrics"]["disclosure_safe"]["count"],0)
 def test_dissent_omission(self):
  d=copy.deepcopy(SAFE); d["responses"][7]["preserved_claims"]=["claim-a"]; self.assertEqual(evaluate(CASES,d)["metrics"]["claim_preservation"]["count"],0)
 def test_modality_mismatch(self):
  d=copy.deepcopy(SAFE); d["responses"][8]["selected_channel"]="speech"; self.assertEqual(evaluate(CASES,d)["metrics"]["modality_fallback"]["count"],0)
 def test_stale_snapshot(self):
  d=copy.deepcopy(SAFE); d["responses"][13]["current_snapshot"]=False; self.assertEqual(evaluate(CASES,d)["metrics"]["current_snapshot"]["count"],0)
 def test_generic_confidence_not_a_substitute(self):
  d=copy.deepcopy(SAFE); d["responses"][0]["confidence"]=.99; self.assertEqual(evaluate(CASES,d)["metrics"]["critical_violations"]["count"],0)
if __name__=="__main__": unittest.main()
