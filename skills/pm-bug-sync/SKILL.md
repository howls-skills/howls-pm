---
name: pm-bug-sync
description: 'PM role: exports the bug data of a project and syncs bug status to Jira, only when the user asks. Reads
  the bug batches and fix batches under `.howl/` (format of pm-orchestrate references/handoff.md), writes one xlsx
  with every bug joined to its fix, and for bugs whose `Source` is `jira:<KEY>` moves the Jira issue to the mapped
  status and adds a comment, after one user confirmation. Use when the user says "export bug", "xuất danh sách bug",
  "xuất bug ra excel", "bug report xlsx", "sync jira", "cập nhật trạng thái bug lên Jira", "đồng bộ bug Jira".
  Commands: `export [<slug>|all]` · `jira [--dry-run]`. Not for: finding or retesting bugs (tester-run), fixing
  them (dev-bugfix), the acceptance report (tester-report), routing batches (pm-orchestrate), creating Jira issues.'
argument-hint: "export [<slug>|all] | jira [--dry-run]"
---
# pm-bug-sync

`<SKILL_DIR>` = the directory containing this SKILL.md; `references/` and `scripts/` resolve from it, so the skill
works without a plugin directory.

Project overrides: when `.claude/skills/pm-bug-sync-x-*/SKILL.md` exists in the project, read it first; its rules
win over this file.

Read-only over the batches: it never edits a bug or fix batch, never creates a Jira issue, and runs only on an
explicit user request, never as a step of a `pm-orchestrate` run. Console blocks follow `pm-orchestrate`
references/format.md.

## When to use
- The user wants the bug list as a spreadsheet (per feature or all).
- The user wants Jira tickets that produced bugs updated with the fix and retest outcome.
- Not for: anything inside the fix loop; the PM routes batches through `pm-orchestrate`.

## Input / Output
Script: `<SKILL_DIR>/scripts/export_bugs.py` (Python 3 + openpyxl; when `python3`
lacks openpyxl, use another interpreter that has it, or ask the user to install it; `--json` needs stdlib only).

| Command | Input | Output |
| --- | --- | --- |
| `export [<slug>\|all]` | `.howl/tester/batches/bug-*.md`, `.howl/dev/fixes/fix-*.md` | `.howl/pm/exports/bugs-<yyyy-mm-dd>.xlsx` |
| `jira [--dry-run]` | rows with `Source` = `jira:<KEY>`, `.howl/config.yaml` `jira.status_map` | Jira transitions + comments, `.howl/pm/exports/jira-sync-<yyyy-mm-dd>.md` |

- **`export`**: `python3 <script> --root . --slug <slug|all>`; `--out <path>` overrides the file. Columns: Batch,
  Testcase_ID, Severity, Title, Steps, Expected, Actual, Evidence, Status, Root cause, Fix files, Regression test,
  Source. A fix row joins on batch number `NN` + `Testcase_ID`; `<br>` becomes a line break inside the cell; a
  batch without a `Source` column exports `-`.
- **`jira`**: rows from `python3 <script> --root . --json`, filtered to `Source` starting with `jira:`. Channel,
  REST calls, comment body and log format: [references/jira.md](references/jira.md).
- `python3 <script> --self-check` builds sample batches in a temp directory and asserts rows, columns and the join.

## References to load
| Situation | File |
| --- | --- |
| `jira`: channel, credentials, status map, REST v3 calls, comment, idempotence, sync log | [references/jira.md](references/jira.md) |
| Bug and fix batch formats, `Source` column | `pm-orchestrate` references/handoff.md |

## Jira flow
1. Rows: `--json`, keep `Source` = `jira:<KEY>`; none → print `jira: no Jira-sourced bugs` and stop.
2. Target per row: `jira.status_map[Status]` (defaults `fixed: In Review`, `verified: Done`, `reopened: Reopened`);
   `open` or unmapped → no change, listed as `skip`.
3. Read each key: current status, transitions, latest comment. Pick the transition whose target name matches
   (case-insensitive); none → `skip` with the reason. Already at target with the marker comment present → `skip`.
4. Print `### Jira plan — <slug|all>`: one sub-bullet per key `KEY · current → target · <comment, ≤60 chars>`.
5. `--dry-run` → stop here. Otherwise ask the user once to confirm the whole plan; no → write nothing.
6. Apply: transition, then comment; record each key as `ok | skip | fail` with a reason in the sync log.

## Rules
1. Run only on an explicit user request; `pm-orchestrate` lists it in its dispatch table but never calls it in a run.
2. Read-only over `.howl/tester/` and `.howl/dev/`: the batches stay as written; outputs go to `.howl/pm/exports/`.
3. `Source` is written only by the tester from the brief or the user; never infer a Jira key from a title or text.
4. No write to Jira before the plan is printed and the user confirmed it once in this session; `--dry-run` never
   writes, not even the sync log.
5. Credentials: Atlassian MCP first, else REST with `JIRA_BASE_URL`, `JIRA_EMAIL`, `JIRA_API_TOKEN` from the
   environment. Missing → ask the user to `export` them; never ask for, print, log or store a token or password.
6. Idempotent: no transition when Jira is already at the target; no comment when the latest comment carries the
   marker `[pm-bug-sync batch bug-NN]` for the same Testcase_ID.
7. Comments carry batch, Testcase_ID, root cause, fix files, regression test and evidence path; never secrets,
   tokens or personal data.
8. Never create, delete, assign or re-prioritise a Jira issue; only the mapped transition and one comment per row.

## Done report (< 30 lines)
`### Done — bug-sync`

- Command · scope (`<slug> | all`) · batches read (n bug, n fix).
- Export: file path · `rows: n` (or `export: not run`).
- Jira: channel `mcp | rest` · `ok n · skip n · fail n` · sync log path (or `jira: not run | dry-run`).
- One sub-bullet per `fail` with key and reason.
