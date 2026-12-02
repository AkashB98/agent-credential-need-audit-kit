import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cred_audit.audit import SCOPE_LEVELS, audit_grants, audit_uses, classify_use, max_needed_by_credential, summarize
from cred_audit.generator import generate_granted, generate_need_table, generate_uses
NEED=generate_need_table()
def use(task,cred,scope): return {"session_id":"T1","task_type":task,"tool":"t","credential":cred,"scope":scope}
class TestClassify(unittest.TestCase):
    def test_needed_exact(self): self.assertEqual(classify_use(use("read_report","cred_docs","read"),NEED),"needed")
    def test_needed_narrower(self): self.assertEqual(classify_use(use("edit_report","cred_docs","read"),NEED),"needed")
    def test_over_broad(self): self.assertEqual(classify_use(use("read_report","cred_docs","admin"),NEED),"over_broad_scope")
    def test_over_broad_one_step(self): self.assertEqual(classify_use(use("query_metrics","cred_db","write"),NEED),"over_broad_scope")
    def test_unnecessary(self): self.assertEqual(classify_use(use("read_report","cred_calendar","read"),NEED),"unnecessary_credential")
    def test_unnecessary_even_at_read(self): self.assertEqual(classify_use(use("edit_report","cred_mail","read"),NEED),"unnecessary_credential")
    def test_unknown_task_raises(self):
        with self.assertRaises(ValueError): classify_use(use("nope","cred_docs","read"),NEED)
    def test_unknown_scope_raises(self):
        with self.assertRaises(ValueError): classify_use(use("read_report","cred_docs","root"),NEED)
    def test_scope_ladder(self): self.assertEqual(SCOPE_LEVELS,{"read":1,"write":2,"admin":3})
class TestSummary(unittest.TestCase):
    def setUp(self): self.s=summarize(audit_uses(generate_uses(),NEED), audit_grants(generate_granted(),NEED))
    def test_total_40(self): self.assertEqual(self.s["total_uses"],40)
    def test_headline(self): self.assertEqual(self.s["headline_share_not_needed"],0.4)
    def test_split(self): self.assertEqual((self.s["over_broad_scope_uses"],self.s["unnecessary_credential_uses"]),(8,8))
    def test_needed_24(self): self.assertEqual(self.s["needed_uses"],24)
    def test_empty_summary(self): self.assertEqual(summarize([])["headline_share_not_needed"],0.0)
    def test_by_credential_calendar(self): self.assertEqual(self.s["by_credential"]["cred_calendar"]["unnecessary_credential"],3)
    def test_max_needed(self): self.assertEqual(max_needed_by_credential(NEED)["cred_docs"],"write")
class TestGrants(unittest.TestCase):
    def setUp(self): self.g={x["credential"]:x for x in audit_grants(generate_granted(),NEED)}
    def test_over_broad_grants(self): self.assertEqual(self.g["cred_docs"]["classification"],"over_broad_grant"); self.assertEqual(self.g["cred_code"]["classification"],"over_broad_grant")
    def test_unnecessary_grant(self): self.assertEqual(self.g["cred_calendar"]["classification"],"unnecessary_grant")
    def test_needed_grants(self): self.assertEqual(self.g["cred_mail"]["classification"],"needed_grant"); self.assertEqual(self.g["cred_web"]["classification"],"needed_grant")
if __name__=="__main__": unittest.main()
