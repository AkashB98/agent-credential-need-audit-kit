# agent-credential-need-audit-kit

**Agents routinely use credentials their task never needed — and "the agent
had access" hides that completely.** This kit audits the *usage* side: it
compares, for every tool call in a synthetic agent session log, three sets —
what the agent was **granted**, what the task **actually needed** (a
credential-need table per task type), and what it **actually used** — and
reports how much use was waste.

## Headline (seeded, computed — not scripted)

| | uses | share |
|---|---|---|
| Total credential uses | 40 | 1.00 |
| Needed | 24 | 0.60 |
| **Not needed — headline** | **16** | **0.40** |
| ↳ (i) Over-broad scope — right credential, wider scope than needed | 8 | 0.20 |
| ↳ (ii) Unnecessary credential — credential not needed for the task at all | 8 | 0.20 |

The grant side tells the same story before a call is even made: of 6 grants,
2 are over-broad (`cred_docs` and `cred_code` held at `admin` where `write`
is the most any task needs) and 1 is unnecessary (`cred_calendar`, needed by
no task type).

## Sibling: the grant side

This kit is the **usage side**. The grant side — what standing access a role
*should* have vs. what it was actually granted, including wildcard and
implication creep — is
[mcp-gateway-governance-kit](https://github.com/akashbhargava/mcp-gateway-governance-kit)
(`~/workspace/builds/mcp-gateway-governance-kit/` locally). Read together:
that kit asks "was this access over-granted?", this one asks "was this
access over-*used*, on this specific task?"

Explicitly **out of scope** (handled by sibling kits, by design): detecting
secrets appearing in tool outputs (see `pre-commit-secret-guard` /
`tool-output-pii-redactor`), and identity / authentication verification
(see `agent-identity-verification-kit`). This kit does neither.

## What it proves about the author

- **Least-privilege reasoning as code, not prose** — granted vs. needed vs.
  used is a three-way join with a precise waste taxonomy, not a vibe check.
- **Eval discipline** — planted waste with exact pinned counts; the golden
  eval report is byte-stable across runs, so any regression is a diff.
- **Honest scope control** — the two tempting adjacent problems (output
  secret-scanning, identity) are deliberately excluded and named.

## Model

- **Scope ladder** (per credential, never across credentials):
  `read (1) < write (2) < admin (3)`. "Write" is an abstraction — compose/send
  for mail, edit for docs, update for a database.
- **Need table** (`fixtures/need_table.json`) — 5 task types, each mapping
  credential → maximum scope that task actually needs.
- **Session logs** (`fixtures/sessions.jsonl`) — 40 seeded tool calls, each
  recording `task_type`, `tool`, `credential`, and `scope` used.
- **Granted set** (`fixtures/granted.json`) — 6 fake credentials
  (`cred_docs`, `cred_mail`, `cred_db`, `cred_web`, `cred_code`,
  `cred_calendar`). Fake ids only; no real-looking keys anywhere.

Classification per use: `needed` (credential needed, scope ≤ needed),
`over_broad_scope` (credential needed, scope > needed), or
`unnecessary_credential` (credential absent from the task's need entry).

## Quickstart

```bash
python3 demo.py                 # end-to-end, exits 0
python3 cli.py summary          # headline summary JSON, exits 0
python3 cli.py audit            # full report JSON, exits 1 (waste found)
python3 cli.py generate         # regenerate the synthetic dataset to stdout
python3 -m unittest discover -s tests -v
python3 evals/run_evals.py      # 13/13 golden evals, writes evals/eval_report.json
```

Stdlib only. No network, no installs.

## POC framing

This is a proof of concept on fully synthetic, seeded data. It demonstrates
the audit method — the three-way comparison and the waste taxonomy — in a
form where the ground truth is known exactly, so the method itself can be
verified. Wiring it to a real agent runtime means replacing the fixtures
with exported tool-call logs, a need table maintained per task type, and the
runtime's granted-credential export; the classification logic is unchanged.

## Honest limits

- The need table is asserted, not learned: if a task's real need is broader
  than the table says, correct uses will be flagged as waste. Garbage need
  table in, garbage audit out.
- The three-step scope ladder is a simplification. Real scope systems
  (OAuth scopes, cloud IAM) have partial orders, not a single ladder; the
  per-credential ladder here would need to become a per-credential partial
  order.
- Precision/recall here are fixture scores (planted waste, exact counts),
  not claims about real agent logs.
- An "unnecessary" use is waste relative to the stated task — it is not, by
  itself, evidence of malice, compromise, or a policy violation.

## Layout

```
cred_audit/   audit.py (classification + summary), generator.py (seeded data),
              validation.py, report.py
fixtures/     need_table.json, granted.json, sessions.jsonl (40 uses)
evals/        run_evals.py + eval_report.json (byte-stable)
tests/        unittest suite
cli.py  demo.py
```

MIT — see `LICENSE`.
