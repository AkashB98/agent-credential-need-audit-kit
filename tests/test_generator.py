import json, os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cred_audit.generator import generate_granted, generate_need_table, generate_uses
from cred_audit.validation import validate_dataset
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class TestGenerator(unittest.TestCase):
    def test_deterministic(self): self.assertEqual(generate_uses(),generate_uses())
    def test_counts(self): self.assertEqual(len(generate_uses()),40)
    def test_session_ids_unique_ordered(self):
        ids=[u["session_id"] for u in generate_uses()]; self.assertEqual(ids,[f"S{i:03d}" for i in range(1,41)])
    def test_validates(self): self.assertEqual(validate_dataset(generate_need_table(),generate_granted(),generate_uses()),[])
    def test_fixtures_match_generator(self):
        need=json.load(open(os.path.join(ROOT,"fixtures","need_table.json"))); self.assertEqual(need,generate_need_table())
        granted=json.load(open(os.path.join(ROOT,"fixtures","granted.json"))); self.assertEqual(granted,generate_granted())
        uses=[json.loads(l) for l in open(os.path.join(ROOT,"fixtures","sessions.jsonl")) if l.strip()]; self.assertEqual(uses,generate_uses())
    def test_no_real_looking_secrets(self):
        blob=json.dumps([generate_need_table(),generate_granted(),generate_uses()])
        for bad in ("AKIA","sk-","ghp_","-----BEGIN","password"): self.assertNotIn(bad,blob)
if __name__=="__main__": unittest.main()
