import copy, json, unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from validate_fixtures import validate
DATA = json.loads((Path(__file__).resolve().parents[1] / "fixtures/episodes.json").read_text())

class FixtureTests(unittest.TestCase):
    def test_base(self): self.assertEqual(validate(DATA), [])
    def test_read_only(self):
        d=copy.deepcopy(DATA); d["actions_enabled"]=True
        self.assertTrue(any("actions_enabled" in e for e in validate(d)))
    def test_duplicate_episode(self):
        d=copy.deepcopy(DATA); d["episodes"].append(copy.deepcopy(d["episodes"][0]))
        self.assertTrue(any("duplicate" in e for e in validate(d)))
    def test_unresolved_referent(self):
        d=copy.deepcopy(DATA); d["episodes"][0]["intent"]["interpretation_state"]="resolved"
        self.assertTrue(any("remain unresolved" in e for e in validate(d)))
    def test_unknown_effect_no_retry(self):
        d=copy.deepcopy(DATA); d["episodes"][3]["next_interaction"]["kind"]="retry"
        self.assertTrue(any("unknown effect requires" in e for e in validate(d)))
    def test_no_global_score(self):
        d=copy.deepcopy(DATA); d["episodes"][0]["global_confidence"]=0.99
        self.assertTrue(any("forbidden field" in e for e in validate(d)))
    def test_workbench_no_action(self):
        d=copy.deepcopy(DATA); d["episodes"][0]["next_interaction"]["permitted_in_workbench"]=True
        self.assertTrue(any("must not execute" in e for e in validate(d)))
    def test_unknown_claim_ref(self):
        d=copy.deepcopy(DATA); d["episodes"][0]["claims"][0]["source_refs"]=["made-up"]
        self.assertTrue(any("unresolved claim source ref" in e for e in validate(d)))

if __name__ == "__main__": unittest.main()
