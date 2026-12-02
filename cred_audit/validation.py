"""Input validation: returns a list of error strings (empty = valid)."""
from __future__ import annotations
from .audit import SCOPE_LEVELS
def validate_dataset(need_table, granted, uses):
    errs = []
    if not isinstance(need_table, dict) or not need_table: errs.append("need_table must be a non-empty object")
    else:
        for task, needed in need_table.items():
            if not isinstance(needed, dict) or not needed: errs.append(f"need_table[{task}] must be a non-empty object")
            else:
                for cred, scope in needed.items():
                    if scope not in SCOPE_LEVELS: errs.append(f"need_table[{task}][{cred}] unknown scope {scope!r}")
    seen=set()
    for g in granted:
        if set(g) != {"credential","scope"}: errs.append(f"grant keys must be credential+scope: {g!r}")
        elif g["scope"] not in SCOPE_LEVELS: errs.append(f"grant unknown scope {g['scope']!r}")
        if g.get("credential") in seen: errs.append(f"duplicate grant for {g.get('credential')!r}")
        seen.add(g.get("credential"))
    for u in uses:
        if set(u) != {"session_id","task_type","tool","credential","scope"}: errs.append(f"use keys wrong: {u!r}")
        else:
            if u["scope"] not in SCOPE_LEVELS: errs.append(f"use unknown scope {u['scope']!r}")
            if isinstance(need_table, dict) and u["task_type"] not in need_table: errs.append(f"use unknown task_type {u['task_type']!r}")
    return errs
