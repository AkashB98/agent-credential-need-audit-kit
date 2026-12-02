#!/usr/bin/env python3
"""End-to-end demo on seeded synthetic fixtures. Exits 0 on success."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cli import load_fixtures
from cred_audit.report import build_report
from cred_audit.validation import validate_dataset
def main():
    need, granted, uses = load_fixtures()
    assert validate_dataset(need, granted, uses) == []
    s = build_report(need, granted, uses)["summary"]
    print(f"total uses: {s['total_uses']}")
    print(f"needed: {s['needed_uses']}  over-broad scope: {s['over_broad_scope_uses']}  unnecessary credential: {s['unnecessary_credential_uses']}")
    print(f"HEADLINE share of uses the task did not need: {s['headline_share_not_needed']:.2f}")
    print(f"  over-broad scope share: {s['share_over_broad_scope']:.2f}")
    print(f"  unnecessary credential share: {s['share_unnecessary_credential']:.2f}")
    print(f"grants: {s['grants']}")
    assert s["headline_share_not_needed"] == 0.4
    print("demo OK")
    return 0
if __name__ == "__main__": raise SystemExit(main())
