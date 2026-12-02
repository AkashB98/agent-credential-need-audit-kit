import io, json, os, sys, unittest
from contextlib import redirect_stdout
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cli
from cred_audit.report import build_report, report_to_json
from cred_audit.generator import generate_granted, generate_need_table, generate_uses
from cred_audit.validation import validate_dataset
class TestCli(unittest.TestCase):
    def run_cli(self,argv):
        buf=io.StringIO()
        with redirect_stdout(buf): code=cli.main(argv)
        return code, buf.getvalue()
    def test_summary_exit0(self):
        code,out=self.run_cli(["summary"]); self.assertEqual(code,0); self.assertEqual(json.loads(out)["headline_share_not_needed"],0.4)
    def test_audit_exit1_when_waste(self):
        code,out=self.run_cli(["audit"]); self.assertEqual(code,1); self.assertEqual(json.loads(out)["summary"]["wasted_uses"],16)
    def test_generate_exit0(self):
        code,out=self.run_cli(["generate"]); self.assertEqual(code,0); self.assertEqual(len(json.loads(out)["uses"]),40)
    def test_report_json_deterministic(self):
        r=build_report(generate_need_table(),generate_granted(),generate_uses()); self.assertEqual(report_to_json(r),report_to_json(build_report(generate_need_table(),generate_granted(),generate_uses())))
    def test_validation_flags_bad_scope(self):
        uses=generate_uses(); uses[0]={**uses[0],"scope":"root"}; self.assertTrue(validate_dataset(generate_need_table(),generate_granted(),uses))
    def test_validation_flags_duplicate_grant(self):
        g=generate_granted()+[generate_granted()[0]]; self.assertTrue(any("duplicate" in e for e in validate_dataset(generate_need_table(),g,generate_uses())))
    def test_no_network_imports(self):
        src=open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"cred_audit","audit.py")).read()
        for bad in ("urllib","socket","requests"): self.assertNotIn(bad,src)
if __name__=="__main__": unittest.main()
