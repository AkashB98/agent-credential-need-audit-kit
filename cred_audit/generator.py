"""Seeded deterministic synthetic data. No randomness, no real data.

Planted waste (pinned by evals/tests):
  40 total credential uses = 24 needed + 8 over-broad scope + 8 unnecessary.
  Headline share not needed = 16/40 = 0.40 (0.20 over-broad + 0.20 unnecessary).
Fake credential ids only (cred_docs, cred_mail, ...); no real-looking keys.
"""
from __future__ import annotations
import copy

NEED_TABLE = {
    "read_report":  {"cred_docs": "read",  "cred_db": "read"},
    "edit_report":  {"cred_docs": "write", "cred_code": "read"},
    "send_summary": {"cred_docs": "read",  "cred_mail": "write"},
    "query_metrics":{"cred_db": "read",    "cred_web": "read"},
    "update_record":{"cred_db": "write",   "cred_code": "write"},
}
GRANTED = [
    {"credential": "cred_calendar", "scope": "read"},
    {"credential": "cred_code", "scope": "admin"},
    {"credential": "cred_db", "scope": "write"},
    {"credential": "cred_docs", "scope": "admin"},
    {"credential": "cred_mail", "scope": "write"},
    {"credential": "cred_web", "scope": "read"},
]
# (task_type, tool, credential, scope) x count -- order is the log order.
_PLAN = [
    # 24 needed uses
    ("read_report","docs.get","cred_docs","read",5),
    ("read_report","db.query","cred_db","read",3),
    ("edit_report","docs.edit","cred_docs","write",4),
    ("edit_report","code.view","cred_code","read",2),
    ("send_summary","mail.send","cred_mail","write",4),
    ("query_metrics","web.search","cred_web","read",3),
    ("update_record","db.update","cred_db","write",3),
    # 8 over-broad scope: right credential, wider level than needed
    ("read_report","docs.get","cred_docs","admin",3),
    ("query_metrics","db.query","cred_db","write",3),
    ("send_summary","docs.get","cred_docs","write",2),
    # 8 unnecessary credential: credential not needed for that task at all
    ("read_report","calendar.list","cred_calendar","read",3),
    ("edit_report","mail.send","cred_mail","write",2),
    ("query_metrics","code.view","cred_code","read",3),
]
def generate_need_table(): return copy.deepcopy(NEED_TABLE)
def generate_granted(): return copy.deepcopy(GRANTED)
def generate_uses():
    uses, n = [], 0
    for task, tool, cred, scope, count in _PLAN:
        for _ in range(count):
            n += 1
            uses.append({"session_id": f"S{n:03d}", "task_type": task, "tool": tool, "credential": cred, "scope": scope})
    return uses
