"""Core audit logic. Stdlib only, deterministic, synthetic data only.

Scope model: every credential uses the same three-step level ladder
read (1) < write (2) < admin (3). The level is an abstraction: for a mail
credential "write" means compose/send, for a docs credential it means edit.
Comparing levels only ever happens inside one credential, so the ladder
never compares unlike resources.
"""
from __future__ import annotations
SCOPE_LEVELS = {"read": 1, "write": 2, "admin": 3}

def _level(scope):
    if scope not in SCOPE_LEVELS:
        raise ValueError(f"unknown scope level: {scope!r}")
    return SCOPE_LEVELS[scope]

def classify_use(use, need_table):
    """Return 'needed', 'over_broad_scope', or 'unnecessary_credential'."""
    task = use["task_type"]
    if task not in need_table:
        raise ValueError(f"unknown task_type: {task!r}")
    needed = need_table[task]
    cred = use["credential"]
    if cred not in needed:
        return "unnecessary_credential"
    if _level(use["scope"]) > _level(needed[cred]):
        return "over_broad_scope"
    return "needed"

def audit_uses(uses, need_table):
    out = []
    for u in uses:
        out.append({**u, "classification": classify_use(u, need_table)})
    return out

def max_needed_by_credential(need_table):
    best = {}
    for needed in need_table.values():
        for cred, scope in needed.items():
            if cred not in best or _level(scope) > _level(best[cred]):
                best[cred] = scope
    return best

def audit_grants(granted, need_table):
    """granted: list of {credential, scope}. Compare vs max needed anywhere."""
    best = max_needed_by_credential(need_table)
    out = []
    for g in granted:
        cred, scope = g["credential"], g["scope"]
        _level(scope)
        if cred not in best:
            cls, needed_scope = "unnecessary_grant", None
        elif _level(scope) > _level(best[cred]):
            cls, needed_scope = "over_broad_grant", best[cred]
        else:
            cls, needed_scope = "needed_grant", best[cred]
        out.append({"credential": cred, "granted_scope": scope, "max_needed_scope": needed_scope, "classification": cls})
    return sorted(out, key=lambda r: r["credential"])

def summarize(audited_uses, audited_grants=None):
    total = len(audited_uses)
    over = sum(1 for u in audited_uses if u["classification"] == "over_broad_scope")
    unnec = sum(1 for u in audited_uses if u["classification"] == "unnecessary_credential")
    needed = total - over - unnec
    waste = over + unnec
    by_cred, by_task = {}, {}
    for u in audited_uses:
        for bucket, key in ((by_cred, u["credential"]), (by_task, u["task_type"])):
            b = bucket.setdefault(key, {"total":0,"needed":0,"over_broad_scope":0,"unnecessary_credential":0})
            b["total"] += 1; b[u["classification"]] += 1
    summary = {
        "total_uses": total, "needed_uses": needed,
        "over_broad_scope_uses": over, "unnecessary_credential_uses": unnec,
        "wasted_uses": waste,
        "headline_share_not_needed": round(waste/total, 4) if total else 0.0,
        "share_over_broad_scope": round(over/total, 4) if total else 0.0,
        "share_unnecessary_credential": round(unnec/total, 4) if total else 0.0,
        "by_credential": dict(sorted(by_cred.items())),
        "by_task_type": dict(sorted(by_task.items())),
    }
    if audited_grants is not None:
        summary["grants"] = {
            "total_grants": len(audited_grants),
            "needed_grants": sum(1 for g in audited_grants if g["classification"]=="needed_grant"),
            "over_broad_grants": sum(1 for g in audited_grants if g["classification"]=="over_broad_grant"),
            "unnecessary_grants": sum(1 for g in audited_grants if g["classification"]=="unnecessary_grant"),
        }
    return summary
