#!/usr/bin/env python3
"""CLI for agent-credential-need-audit-kit. Stdlib only."""
from __future__ import annotations
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cred_audit.generator import generate_granted, generate_need_table, generate_uses
from cred_audit.report import build_report, summary_to_json
from cred_audit.validation import validate_dataset
EXIT_OK, EXIT_WASTE, EXIT_ERROR = 0, 1, 2
ROOT = os.path.dirname(os.path.abspath(__file__))
def load_fixtures():
    need = json.load(open(os.path.join(ROOT,"fixtures","need_table.json")))
    granted = json.load(open(os.path.join(ROOT,"fixtures","granted.json")))
    uses = [json.loads(l) for l in open(os.path.join(ROOT,"fixtures","sessions.jsonl")) if l.strip()]
    return need, granted, uses
def main(argv=None):
    p = argparse.ArgumentParser(prog="cred-audit")
    sub = p.add_subparsers(dest="cmd")
    sub.add_parser("audit"); sub.add_parser("summary"); sub.add_parser("generate"); sub.add_parser("demo")
    a = p.parse_args(argv)
    cmd = a.cmd or "summary"
    if cmd == "generate":
        print(json.dumps({"need_table": generate_need_table(), "granted": generate_granted(), "uses": generate_uses()}, indent=2, sort_keys=True)); return EXIT_OK
    need, granted, uses = load_fixtures()
    errs = validate_dataset(need, granted, uses)
    if errs:
        print("invalid fixtures: " + "; ".join(errs), file=sys.stderr); return EXIT_ERROR
    report = build_report(need, granted, uses)
    if cmd in ("summary","demo"):
        print(summary_to_json(report["summary"]), end="")
        if cmd=="demo":
            s=report["summary"]
            assert s["total_uses"]==40 and s["wasted_uses"]==16, s
            print("demo OK: headline share not needed = 0.40 (8 over-broad + 8 unnecessary of 40)")
        return EXIT_OK
    # audit: exit 1 when waste exists (like a linter finding issues)
    print(json.dumps(report, indent=2, sort_keys=True))
    return EXIT_WASTE if report["summary"]["wasted_uses"] else EXIT_OK
if __name__ == "__main__": raise SystemExit(main())
