"""Deterministic report building."""
from __future__ import annotations
import json
from .audit import audit_grants, audit_uses, summarize
def build_report(need_table, granted, uses):
    audited = audit_uses(uses, need_table)
    grants = audit_grants(granted, need_table)
    return {"summary": summarize(audited, grants), "uses": audited, "grants": grants}
def report_to_json(report): return json.dumps(report, indent=2, sort_keys=True) + "\n"
def summary_to_json(summary): return json.dumps(summary, indent=2, sort_keys=True) + "\n"
