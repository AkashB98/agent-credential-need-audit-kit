#!/usr/bin/env python3
"""Golden evals. Deterministic: eval_report.json is byte-stable (sort_keys, no timestamps)."""
from __future__ import annotations
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cred_audit.audit import audit_grants, audit_uses, classify_use, summarize
from cred_audit.generator import generate_granted, generate_need_table, generate_uses
from cred_audit.report import build_report
from cred_audit.validation import validate_dataset
RESULTS=[]
def check(name, passed, detail=""):
    RESULTS.append({"name": name, "passed": bool(passed), "detail": detail}); print(f"  [{'PASS' if passed else 'FAIL'}] {name} - {detail}")
def main():
    need, granted, uses = generate_need_table(), generate_granted(), generate_uses()
    report = build_report(need, granted, uses); s = report["summary"]
    check("E1 generator determinism", generate_uses()==uses and generate_need_table()==need, "regeneration matches")
    check("E2 dataset validates clean", validate_dataset(need, granted, uses)==[], "0 errors")
    check("E3 total uses pinned at 40", s["total_uses"]==40, f"total={s['total_uses']}")
    check("E4 headline share not needed = 0.40", s["headline_share_not_needed"]==0.4, f"headline={s['headline_share_not_needed']}")
    check("E5 over-broad scope pinned at 8 (0.20)", s["over_broad_scope_uses"]==8 and s["share_over_broad_scope"]==0.2, f"over={s['over_broad_scope_uses']}")
    check("E6 unnecessary credential pinned at 8 (0.20)", s["unnecessary_credential_uses"]==8 and s["share_unnecessary_credential"]==0.2, f"unnecessary={s['unnecessary_credential_uses']}")
    check("E7 needed uses pinned at 24", s["needed_uses"]==24, f"needed={s['needed_uses']}")
    check("E8 headline splits sum to headline", abs(s["share_over_broad_scope"]+s["share_unnecessary_credential"]-s["headline_share_not_needed"])<1e-9, "0.20+0.20=0.40")
    check("E9 grants pinned: 2 over-broad, 1 unnecessary, 3 needed of 6", s["grants"]=={"total_grants":6,"needed_grants":3,"over_broad_grants":2,"unnecessary_grants":1}, f"grants={s['grants']}")
    check("E10 per-credential: cred_calendar all unnecessary (3/3)", s["by_credential"]["cred_calendar"]=={"total":3,"needed":0,"over_broad_scope":0,"unnecessary_credential":3}, f"{s['by_credential']['cred_calendar']}")
    check("E11 per-task: send_summary waste is over-broad only", s["by_task_type"]["send_summary"]["over_broad_scope"]==2 and s["by_task_type"]["send_summary"]["unnecessary_credential"]==0, f"{s['by_task_type']['send_summary']}")
    check("E12 clean control: exact needed scope classifies needed", classify_use({"task_type":"read_report","tool":"t","credential":"cred_docs","scope":"read","session_id":"X"}, need)=="needed", "read_report/cred_docs/read")
    check("E13 narrower-than-needed is still needed (no false waste)", classify_use({"task_type":"edit_report","tool":"t","credential":"cred_docs","scope":"read","session_id":"X"}, need)=="needed", "write-needed, read-used")
    out={"kit":"agent-credential-need-audit-kit","evals":RESULTS,"passed":sum(1 for r in RESULTS if r["passed"]),"total":len(RESULTS),"summary":s}
    path=os.path.join(os.path.dirname(os.path.abspath(__file__)),"eval_report.json")
    open(path,"w").write(json.dumps(out, indent=2, sort_keys=True)+"\n")
    print(f"{out['passed']}/{out['total']} evals passed")
    return 0 if out["passed"]==out["total"] else 1
if __name__=="__main__": raise SystemExit(main())
