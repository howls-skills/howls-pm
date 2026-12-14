# Handoff

Load whenever work crosses roles. Single owner of the bug batch and fix batch formats; `tester-run`, `dev-bugfix`,
`pm-orca` and `pm-herdr` link here. `<SKILL_DIR>` = the `pm-orchestrate` skill directory. Every handoff goes through the PM; no role writes to another role's directory.

## Routes

| From | What | PM sends to | Carrier |
| --- | --- | --- | --- |
| Tester | bugs found on a `ready` feature | Dev owning the module | bug batch |
| Dev | fixes for a bug batch | Tester (`tester-run retest <fix-NN>`) | fix batch |
| Dev reviewer | review finding (`dev-review`) | Dev who wrote the task | review report `.howl/dev/reviews/<slug>.html`, classed per flow.md step 3 |
| Any role | SRS or design gap, contradiction | BA | ledger `Ruling:` + one-line question |
| DevOps | failed deploy, incident (`devops-monitor`) | Dev (code) or DevOps (environment) | `.howl/devops/incidents/` file |

The PM records each route as one ledger line under `## Batches` before forwarding.

## Bug batch — `.howl/tester/batches/bug-NN.md`

Written by `tester-run`, always under `.howl/tester/batches/` whatever the tester's `testlog_dir` (evidence files
stay under `testlog_dir`). `NN` is two digits, increasing per project, never reused.

```markdown
---
batch: bug-NN
created: yyyy-mm-dd
checklist: <path to the .xlsx>
---
# Bug batch bug-NN — <feature slug>

| Testcase_ID | Severity | Title | Steps | Expected | Actual | Evidence path | Status | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-012 | block | <one line> | 1. … 2. … | <observable result> | <observable result> | <testlog_dir>/<business-group>/Screenshots/<menu or API group>/<Testcase_ID>.png | open | - |
```

- `Severity`: `block` (feature unusable or data wrong) · `major` (works with a wrong result or a workaround) ·
  `minor` (cosmetic, wording).
- `Status`: `open` → `fixed` → `verified` or `reopened`; at the start of `retest` the tester sets `fixed` on every
  row the fix batch answers as `fixed`, then `verified` or `reopened` per case. Or `open` → `wontdo` (set by the
  tester at the retest when the fix row is `wontdo`; nothing to retest).
- Only the tester edits this column (the dev writes its own fix batch, never the bug batch); a `reopened` row
  returns in the next routing round.
- Steps are blackbox (UI actions, HTTP calls); no code locations.
- `Source`: `-`, or `jira:<KEY>` when the bug comes from a Jira ticket; a batch without the column reads as `-`.
  The tester writes it from the brief or the user; `pm-bug-sync pull` writes it in the
  new batch it creates from Jira (`Testcase_ID` = the Jira key there); `pm-bug-sync jira` reads it.

## Fix batch — `.howl/dev/fixes/fix-NN.md`

Written by `dev-bugfix batch <bug-NN>`. `NN` is the number of the bug batch it answers (`fix-03` answers `bug-03`),
recorded in the frontmatter; a second round on the same batch appends rows to the same file.

```markdown
---
answers: bug-NN
---
# Fix batch fix-NN
- branch: <branch> · commit: <sha> · created: <yyyy-mm-dd hh:mm>

| Testcase_ID | Root cause | Fix (files) | Regression unit test | Status |
| --- | --- | --- | --- | --- |
| TC-012 | <one sentence, the mechanism> | `<path>`, `<path>` | `<test id>` | fixed |
```

- `Status` ∈ `fixed | wontdo`. `wontdo` = not a bug or will not be fixed: `Root cause` states the reason (works as
  the SRS says, duplicate of `<id>`, out of scope), `Fix (files)` and `Regression unit test` are `-`; the tester
  skips it in the retest. A row the dev cannot fix for now stays out of the table and goes to the PM as one line
  with the reason (needs BA, needs DevOps, not reproducible).
- After the fix batch, the deploy step re-runs (flow.md step 3.5) before the PM forwards it to the tester.

## PM checks before forwarding

`python3 <SKILL_DIR>/scripts/check_batch.py bug-NN [fix-NN]` (needs howls-lib) checks the mechanical part: bug rows
with a unique `Testcase_ID`, a severity, a known status and evidence that exists (http links pass); fix batch
`answers:` matches, every row is in the bug batch, `fixed` names a regression test found in the repo, `wontdo`
states a reason. One line per problem, then `check_batch: … · problems n`; exit 1 → send the batch back to its
author with those lines. Still yours:

- `Testcase_ID`s come from the tester's test cases (the Jira key in a `pm-bug-sync pull` batch).
- Fix batch: the unit suite is green (same-run evidence).
- A row that is really an SRS question → BA route, removed from the dev's assignment.
