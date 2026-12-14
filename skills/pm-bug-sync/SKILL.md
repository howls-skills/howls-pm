---
name: pm-bug-sync
description: 'Export bug/fix batches to xlsx, pull Jira bugs by JQL, and sync bug statuses/comments back to Jira.'
disable-model-invocation: true
argument-hint: "export [<slug>|all] | pull [<JQL>] | jira [--dry-run] | jira deployed [<KEY>...|all] [--dry-run]"
---
# pm-bug-sync

`<SKILL_DIR>` = the directory containing this SKILL.md; `references/` and `scripts/` resolve from it. The script
needs the `howls-lib` skill (`batch_table.py`, the shared bug/fix table parser): found as `$HOWLS_LIB`, then
`<skills dir>/howls-lib/scripts`, `~/.agents/skills/howls-lib/scripts`, `~/.claude/skills/howls-lib/scripts`;
missing → exit 2 with that message (ask the user to install howls-lib).

Project overrides: when `.claude/skills/pm-bug-sync-x-*/SKILL.md` exists in the project, read it first; its rules
win over this file.

Console blocks follow `pm-orchestrate` references/format.md.

## Input / Output
Script: `<SKILL_DIR>/scripts/export_bugs.py` (Python 3 + openpyxl; when `python3`
lacks openpyxl, use another interpreter that has it, or ask the user to install it; `--json` needs stdlib only).

| Command | Input | Output |
| --- | --- | --- |
| `export [<slug>\|all]` | `.howl/tester/batches/bug-*.md`, `.howl/dev/fixes/fix-*.md` | `.howl/pm/exports/bugs-<yyyy-mm-dd>.xlsx` |
| `pull [<JQL>]` | Jira search (argument, else `jira.jql`) | `.howl/pm/exports/jira-bugs-<yyyy-mm-dd>.xlsx`, new `.howl/tester/batches/bug-NN.md` |
| `jira [--dry-run]` | rows with `Source` = `jira:<KEY>` in state `fixed` or `wontdo` | Jira transitions + comments, `.howl/pm/exports/jira-sync-<yyyy-mm-dd>.md` |
| `jira deployed [<KEY>...\|all]` | the given keys (default `all`) in state `fixed` | Jira `Resolved` + resolution `Done`, sync log |

- **`export`**: `python3 <script> --root . --slug <slug|all>`; `--out <path>` overrides the file. Columns: Batch,
  Testcase_ID, Severity, Title, Steps, Expected, Actual, Evidence, Status, Fix status, Root cause, Fix files,
  Regression test, Source. A fix row joins on batch number `NN` + `Testcase_ID`; `<br>` becomes a line break inside
  the cell; a batch without a `Source` column exports `-`.
- **`pull`**, **`jira`**, **`jira deployed`**: flows in [references/jira.md](references/jira.md); `--from-jira` takes
  `--batch-out <path>` to override the new batch file.
- `jira` / `jira deployed`: `--jira-plan <issue-states.json>` computes each row's state, target, transition and
  comment; `--sync-log <results.json>` appends the sync log (flows in [references/jira.md](references/jira.md)).
- `python3 <script> --self-check` builds sample batches and a sample Jira search in a temp directory and asserts
  rows, columns, the join, the pull, the Jira plan and the sync log.

## References to load
| Situation | File |
| --- | --- |
| Any Jira command: config, the `jira` and pull flows, channel and login, REST v2 calls, resolution, comment, sync log | [references/jira.md](references/jira.md) |
| Bug and fix batch formats, `Source`, `wontdo` | `pm-orchestrate` references/handoff.md |

## Rules
1. Run only on an explicit user request; `pm-orchestrate` lists it in its dispatch table but never calls it in a run.
2. Read-only over `.howl/tester/` and `.howl/dev/`: existing batches stay as written; `pull` only creates a new
   batch; other outputs go to `.howl/pm/exports/`.
3. `Source` is written by the tester from the brief or the user, or by `pull` from the Jira key; never infer a Jira
   key from a title or text.
4. No write to Jira before the plan is printed and the user confirmed it once in this session; `--dry-run` never
   writes, not even the sync log.
5. Secrets: never ask for, type, read, print, log or store a password, OTP, cookie or API token; the user logs in
   in the browser window; token env vars are checked for presence only.
6. Idempotent: no transition when Jira is already at the target status and resolution; no comment when the latest
   comment carries the marker `[pm-bug-sync batch bug-NN] <Testcase_ID>: <state>`; `pull` skips batched keys.
7. Comments carry batch, Testcase_ID, state, root cause, fix files, regression test and evidence path; never
   secrets, tokens or personal data.
8. Never create, delete, assign or re-prioritise a Jira issue; only the mapped transition, its resolution and one
   comment per row.

## Done report (< 30 lines)
`### Done — bug-sync`

- Command · scope (`<slug> | all | keys | JQL`) · batches read (n bug, n fix).
- Export: file path · `rows: n` (or `export: not run`).
- Pull: batch path or `none` · `new n · already batched n` · xlsx path (or `pull: not run`).
- Jira: channel `browser | mcp | rest` · `ok n · skip n · fail n` · sync log path (or `jira: not run | dry-run`).
- One sub-bullet per `fail` with key and reason.
