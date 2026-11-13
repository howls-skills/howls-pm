---
name: pm-bug-sync
description: 'PM role: moves bug data between a project and Jira, only when the user asks. Exports the bug and fix
  batches under `.howl/` to one xlsx; pulls Jira bugs by JQL into an xlsx and a new bug batch; moves Jira bugs with
  `Source` `jira:<KEY>` to the mapped status (Fixed, Resolved, Resolved Done after deploy) with a comment, after one
  user confirmation. Jira Server/DC (SSO + OTP) through a browser the user logs into (Orca, else Playwright); Jira
  Cloud through Atlassian MCP or REST. Use when the user says "export bug", "xuất danh sách bug", "xuất bug ra
  excel", "bug report xlsx", "pull bug jira", "kéo bug từ jira", "export bug từ jira", "sync jira", "cập nhật trạng
  thái bug lên Jira", "đồng bộ bug Jira", "đã deploy, đóng bug Jira". Commands: `export [<slug>|all]` · `pull
  [<JQL>]` · `jira [--dry-run]` · `jira deployed [<KEY>...|all] [--dry-run]`. Not for: finding or retesting bugs
  (tester-run), fixing them (dev-bugfix), the acceptance report (tester-report), routing batches (pm-orchestrate),
  creating Jira issues.'
argument-hint: "export [<slug>|all] | pull [<JQL>] | jira [--dry-run] | jira deployed [<KEY>...|all] [--dry-run]"
---
# pm-bug-sync

`<SKILL_DIR>` = the directory containing this SKILL.md; `references/` and `scripts/` resolve from it, so the skill
works without a plugin directory.

Project overrides: when `.claude/skills/pm-bug-sync-x-*/SKILL.md` exists in the project, read it first; its rules
win over this file.

Read-only over the batches, with one exception: `pull` creates a new bug batch, it never edits an existing one. It
never creates a Jira issue and runs only on an explicit user request, never as a step of a `pm-orchestrate` run.
Console blocks follow `pm-orchestrate` references/format.md.

## When to use
- The user wants the bug list as a spreadsheet (per feature or all).
- The user wants the open Jira bugs pulled into the project so the dev can fix them.
- The user wants Jira tickets updated after a fix, a won't-do decision, or a deploy.
- Not for: anything inside the fix loop; the PM routes batches through `pm-orchestrate`.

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
- **`pull`**: search through the channel, save the issues JSON, then `python3 <script> --root . --from-jira
  <issues.json>` (`--batch-out <path>` overrides the batch file). Keys already in any batch are skipped; none new →
  no batch. Mapping: [references/jira.md](references/jira.md#pull).
- **`jira`** / **`jira deployed`**: rows from `python3 <script> --root . --json`, filtered to `Source` starting
  with `jira:`.
- `python3 <script> --self-check` builds sample batches and a sample Jira search in a temp directory and asserts
  rows, columns, the join and the pull.

## References to load
| Situation | File |
| --- | --- |
| Any Jira command: channel, login, config, REST v2 calls, resolution, pull mapping, comment, sync log | [references/jira.md](references/jira.md) |
| Bug and fix batch formats, `Source`, `wontdo` | `pm-orchestrate` references/handoff.md |

## Channel
`.howl/config.yaml` `jira.channel`, default `browser`:
- `browser` (Jira Server/DC, SSO + OTP): Orca's embedded browser on a dedicated `howl-<project>` profile when
  `orca status --json` reports the runtime reachable, else Playwright MCP from `.howl/bin/playwright-mcp.sh`
  (`pm-init` installs it); open `jira.base_url`; a login page → the user logs in and enters the OTP in the opened
  window, the agent waits for the user to say done. REST v2 runs in the page (`orca eval` or `browser_evaluate`) with
  `fetch(..., {credentials: 'include'})`. 401 → stop and ask the user to log in again.
- `mcp` / `rest` (Jira Cloud): Atlassian MCP, or curl with token env vars.

## Jira flow (`jira`, `jira deployed`)
1. Rows: `--json`, keep `Source` = `jira:<KEY>`; none → print `jira: no Jira-sourced bugs` and stop.
2. State per row (`fixed` / `wontdo`, rules in references/jira.md); target = `jira.status_map[state]`
   (`jira deployed`: `status_map.deployed` for rows in state `fixed` among the given keys). Other rows → `skip`.
3. Log in (browser channel), read each key: status, resolution, transitions, latest comment. No transition to the
   target → `skip` with the reason. Already at target with the marker comment present → `skip`.
4. Print `### Jira plan — <command> · <slug|all|keys>`: one sub-bullet per key
   `KEY · current → target (resolution) · <comment, ≤60 chars>`.
5. `--dry-run` → stop here. Otherwise ask the user once to confirm the whole plan; no → write nothing.
6. Apply: transition (with resolution, fallback per references/jira.md), then comment; record each key as
   `ok | skip | fail` with a reason in the sync log.

## Pull flow
1. JQL from the argument, else `jira.jql`; log in; page the search; save the JSON.
2. Run `--from-jira`; print `### Pull — <n> issues`: new batch path, `new n · already batched n`, xlsx path.
3. Tell the user the batch is ready to route to a dev (`pm-orchestrate` or `dev-bugfix batch bug-NN`).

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
