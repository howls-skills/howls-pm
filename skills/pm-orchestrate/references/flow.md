# Flow

Load for every run. `<SKILL_DIR>` = the `pm-orchestrate` skill directory. One run = recall → explore & clarify → BA (`ba` pane / subagent) → Gate 1 → parallel Frontier DAG build & test → integration review & fix loop → docs pass → Gate 2 → release and study. Roles and boundaries: SKILL.md `## Roles`. A missing role skill uses the SKILL.md fallback.

## Step 0 · Recall and size

1. Dirty tree → one warning line, continue.
2. `bash <SKILL_DIR>/scripts/run_scan.sh` (read-only) prints one line per finding, then a count line:
   - `ledger: <slug> …` → resume ritual of [run-state.md](run-state.md); do not re-plan. Several → ask which one.
   - `side-file: <path>` (a `.md` in `.howl/pm/runs/` that is no ledger) → move it into `.howl/pm/runs/<slug>/` (or ask when no slug fits).
   - `draft: <slug> · <path>` (no ledger; `.html`, or `.md` of an older run) → for this slug, reuse them, write only what is missing in step 1, go to Gate 1.
   - `deferred: <title> · part <n of m> · <plan>` (plan `## Parts` row still `todo`) → list them as next parts.
3. `pm-case-study recall <intent>` (≤5 cases) → keep the hits in view for the whole run.
4. The codebase map is missing or stale → `dev-codemap` before planning. No `<!-- howl:context -->` block in `AGENTS.md` → suggest `pm-init context` once (one line); never auto-run it.
5. **Explore & clarify, before anything is written.** Facts are yours to find; only decisions go to the user. Take a first size from the SKILL.md table (step 6 fixes it once the answers are in).
   - **M / L**: dispatch ONE `Explore` subagent (`model: sonnet`) to read `.howl/dev/project.md` and the touched area and write **shared exploration notes** to `<TEAM>/context.md` (under `pm-orca`) or `.howl/pm/runs/<slug>/context.md` (under `subagents`), ≤120 lines: existing feature patterns to mirror, exact `file:line` entry points, test helper patterns, latest migration, API/error conventions and UI tokens. Read that note (not raw source files) and list every decision you can already see (roles and permissions, delete behaviour, states, limits, what a screen shows and filters, edge cases).
   - **S**: ask only decisions that change the size or split.
   - Ask all decisions as one numbered list in the same message as the executor question (0.7): one stop for the user. Each question carries `Recommended: <answer> — <reason>` and is worded so "yes" accepts it. Unanswered after one re-ask → apply the recommendation and record a `Ruling:`. Answers become decided input for BA; Gate 1 carries only new questions that writing the documents raised. Several independent goals → offer to split; extras go to `deferred.md`.
6. Size per the SKILL.md table; confirm the feature slug (kebab-case).
7. Executor question (every run, every size; no default, no silent fallback; a resumed run keeps the ledger's `executor`). Ask ONE question, `executor: subagents | pm-orca | pm-herdr (deprecated)`, marking an unavailable one with what is missing and refusing it until fixed:
   - `subagents`: always available.
   - `pm-orca`: `pm-orca` installed, `cwd` is inside a git repo (otherwise mark unavailable: needs a git repo), `orca status --json` reports `runtime.reachable: true` (CLI off PATH on macOS: `/Applications/Orca.app/Contents/Resources/bin/orca`) and the root pane runs claude.
   - `pm-herdr`: `printenv HERDR_ENV` is `1` and `pm-herdr` installed. Chosen → rename the pane before step 1: `herdr pane rename "$HERDR_PANE_ID" "pm - <provider> <your model> - <account>"`.

   The request already names the executor → that is the answer; still check availability. Pane executor rules: [delegation.md](delegation.md#pane-executors).

## Step 1 · Analyse (BA) and split (PM)

- **BA**: writes `status: draft` artifacts under `.howl/ba/` from the step 0.5 answers and the shared exploration notes (`context.md`):
  - **M / single-module CRUD** (stays inside existing repo layout, no ADR, no complex state machine): ONE compact `.howl/ba/srs/<slug>.html` with an inline `## Technical notes & Test seams` section (exact table/column names, API paths, error codes, test seams) — no separate `design/<slug>.html` needed — plus `.howl/ba/DESIGN.md` diff when screens change (`ba-ui`).
  - **L** (new module/service, complex schema/state machine, cross-module or ADR): `.howl/ba/srs/<slug>.html` (`ba-srs`) + `.howl/ba/design/<slug>.html` (`ba-design`, deltas & seams only, never duplicating SRS field/endpoint tables) + `.howl/ba/DESIGN.md` diff when screens change (`ba-ui`).
  - **Who writes them**:
    - `pm-orca`: **load `pm-orca` here in Step 1 (BEFORE `EnterPlanMode`)**, run `init.sh --slug <slug>` (pre-gate, no branch switch), open the `ba` pane (`agy` `auto-neon`, `models.<provider>.ba`) and send ONE consolidated brief `BA-<slug>` (with `file:` paths for `ba-srs`, optional `ba-design`, `ba-ui`, the Step 0.5 answers and `<TEAM>/context.md`). Wait for `BA-<slug>` to finish and check the drafts once; anything still open becomes a Gate 1 question (never enter Gate 1 before BA drafts exist on disk, and never do more than one correction round).
    - `subagents` (`pm-herdr`: its BA pane): a BA subagent (`opus`), M in one brief, L in one or two; same one-check cap.
  - A request carrying an error or regression puts the reproduction and suspected area in the SRS input; root cause belongs to `dev-bugfix`.
- **PM**: writes the task plan from [../templates/plan.template.md](../templates/plan.template.md), cut into vertical slices forming a **Frontier DAG**. Each task is one narrow, complete path through every layer its behaviour crosses (schema → logic → interface → test), ends in one observable behaviour and one **fast targeted `Verify` command** that can fail, and fits one fresh worker context (a brief over 30 lines is two tasks). A layer-only task requires `layer-only: <reason>` (mechanical expand → migrate → contract refactor, or single-layer behaviour). Each task declares owner role, tier, `Depends on`, `Files` and SRS rows; `Depends on` defines the Frontier DAG (`Wave` is optional display grouping).
  - More than ~8 tasks → `## Parts`; part 1 is the most important self-contained slice.

## Step 2 · Gate 1

Drafts sit on disk before Plan mode starts (`status: draft`; `DESIGN.md` additions as an uncommitted diff), and so does the run report: the PM creates `.howl/pm/reports/<slug>.html` ([format.md](format.md#run-report)) and fills goal and scope in plain language, the task DAG flowchart, the task table, links to the SRS/design and the open risks. Slice check row by row before Plan mode: every task's `Files` reach every layer its behaviour crosses; a single-layer row is re-cut or marked `layer-only: <reason>` and listed in the Gate 1 block.
`EnterPlanMode` with the `Gate 1` block of [format.md](format.md#gate-1): links to the BA drafts, run report, task plan, team switches and decision questions (BA's Open questions, then the plan's) renumbered as one list, each with `Recommended:`.

- `tester: off | happy | normal | carefully`: `.howls-tester.json` `level` when set; otherwise by risk. `happy` is default (`tester-testcase` fast-path); `normal` when the SRS has a state machine or approval flow, a role × action matrix, money or non-recoverable data, or external input; `carefully` only when requested. Name the SRS section behind any level above `happy` in the Gate 1 block. Propose `off` when nothing can be tested blackbox.
- `devops: on | off`: on when `.howl/config.yaml` has `envs:`. `executor`: as chosen in step 0.

`ExitPlanMode` = approval; unanswered questions adopt their recommendation as a `Ruling:`. Rejected → revise drafts in place.

After approval, before any code:
- Copy the approved plan (when Plan mode wrote an external plan file) into `.howl/pm/plans/<slug>.md`; set the status of SRS, design (when present), plan and run report with `bash <SKILL_DIR>/scripts/set_status.sh <file> approved` (only that field; never rewrite the whole file); write ledger `.howl/pm/runs/<slug>.md` with `baseline_commit` and `plan: .howl/pm/plans/<slug>.md` (never an out-of-repo path); later parts → `deferred.md`.
- Under `pm-orca`: close the `ba` pane immediately and run `init.sh --slug <slug> --branch` (or `--keep-branch`).
- **Context hygiene**: all approved state now lives on disk; on large runs where PM context is already heavy after exploration/drafting, run `/compact` at this phase boundary before dispatching workers.
- SRS entity, field, state, role and rule sections are human-owned from here; changing one requires a new Gate 1 for that section.

## Step 3 · Build, test & integration review (Frontier DAG)

Three tracks start together; the PM routes between them without artificial wave barriers.

- **DevOps** (when on): `devops-pipeline` (lint/build/unit + C1 gate) and `devops-deploy` for the test environment.
- **Dev (Frontier DAG)** — dispatch any task whose `Depends on` are all `done` and whose `Files` do not overlap any currently `doing` task, up to the concurrency cap:
  1. Ledger `doing (<owner>)` before the brief goes out. Brief points at `context.md`, SRS/Design §, `file:` skill path and targeted `Verify`.
  2. `dev-implement` (mode `vertical` by default; **no separate `.howl/dev/plans/<task>.md` file** when the brief already specifies `Files`, `Sources`, `Test seams` and `Verify`), testing at the design's seams with fast targeted test runs.
  3. **Verify & merge**: executor `subagents` → a `sonnet` verify & merge subagent; executor `pm-orca` → its `scripts/merge.sh`, no agent. Either one checks diff stays in `May edit`, verifies report lines and `skills:`, re-runs the task's targeted `Verify` command, merges `--no-ff` into `feat/<slug>` (or integration branch), re-runs targeted test + typecheck, and returns ≤12 lines (`MERGED <sha> | REJECTED | CONFLICT`; `merge.sh` adds `BLOCKED` when `<ROOT>` itself cannot take the merge). Immediately dispatch newly unblocked frontier tasks.
  4. Optional early review (`REVIEW-T-nn`): only for a `hard` task whose contract blocks downstream slices. Standard `easy`/`medium` tasks skip per-task review.
  5. **Parallel 2-axis integration review**: once all dev tasks are merged, launch TWO fresh parallel reviewers on `git diff <baseline_commit>...HEAD`:
     - **Spec axis** (`dev-review review --axis spec`, ≤400 words): SRS + Design + `DESIGN.md` parity.
     - **Standards axis** (`dev-review review --axis standards`, ≤400 words): repo standards + `security.md` + Fowler code-smell baseline.
     Classify findings (table below) and dispatch ALL `patch` blocks in **ONE** fix brief (`REVIEW-FIX-01`) to one dev → verify & merge (step 3.3).
  6. Deploy/local run: when DevOps is on, run `devops-deploy` to test + `devops-monitor`; when DevOps is off, record the local run command in the ledger. Mark the feature `ready`.
- **Tester** (when on): `tester-testcase` from the approved SRS at the Gate 1 level (`happy` uses the lightweight fast-path), then `tester-run` on each `ready` feature, writing results case by case and grouping fails into a bug batch ([handoff.md](handoff.md)).

Review finding classes, decided by the PM before any code changes:

| Class | Meaning | Action |
| --- | --- | --- |
| `intent_gap` | Code matches the SRS but not what the user meant | Back to Gate 1 for that section |
| `bad_spec` | SRS or design is wrong or contradictory | Route to BA, re-approve the section, redo affected tasks |
| `patch` | Code deviates from the SRS, design or standards | Batch into `REVIEW-FIX-01` (or task fix brief) |
| `defer` | Real but out of scope | `.howl/pm/deferred.md`; named in the done report |
| `reject` | Finding is wrong | One-line reason in the ledger |

Spec loopback cap: ≤2 `intent_gap` / `bad_spec` per run; over → stop, show the history, ask. The `patch` loop has its own breaker ([delegation.md](delegation.md#fix-loop-breaker)).

## Step 4 · Fix loop

Starts when every dev task is merged and the first bug batch exists:

1. PM checks the bug batch (`check_batch.py bug-NN`, [handoff.md](handoff.md#pm-checks-before-forwarding)), assigns each row to the owning dev, and sends the batch path.
2. `dev-bugfix batch <bug-NN>` fixes each row with a regression unit test (`strict` TDD) and writes the fix batch.
3. PM runs verify & merge (step 3.3) on the fix (and redeploys test when DevOps is on), then forwards the fix batch to the tester: `tester-run retest <fix-NN>`; rows go `verified` or `reopened`.
4. Repeat until no `block` row is open or the user accepts remaining rows (a `Ruling:` per accepted row). `wontdo` rows close without retest and never block Gate 2. Same row reopened twice → fresh dev one tier up with batch history verbatim.

Tester off: the loop runs on integration `dev-review` findings only.

## Step 5 · Docs pass and Gate 2 (acceptance)

1. **Docs pass** (rule 10), once for the whole run, after the last merge (a Gate 2 rejection that brings new merges
   repeats it). Dev runs `dev-docs sync <slug>` in ROOT on the integration branch (`DOCS` brief under `pm-orca`, dev
   subagent under `subagents`): the wiki pages citing what changed, one changelog bullet per change, the
   owned README sections. Then `node <lib>/wiki.mjs build` and `node <lib>/wiki.mjs check --base <baseline_commit>`
   (`<lib>` = the `howls-lib` `scripts/` directory); findings go back to the same dev until the check exits 0, and
   the dev commits the docs on the integration branch. No `.howl/index.html` → skip the build; the check then
   applies the changelog rule only. The PM re-runs the check (rule 4) and writes the
   ledger `changelog:` line.
2. Run **`dev-review check` ONCE on the final commit** of the integration branch (full unit test suite + C1 ≥ 90% on changed source files + lint + typecheck + build + production parity), then `tester-report` (Tester off: `dev-review` 2-axis review + `check` is the acceptance) → complete the run report (tester verdict and a link to the tester report, review summary, screenshots of the finished feature in `.howl/pm/reports/<slug>.assets/` taken with the Orca browser (rule 13) or reused from the tester's evidence; no UI → no screenshots) → one question to the user naming the report, with verdict, the docs check result (`check: ok` or `no wiki`), open bugs, `wontdo` rows with reasons, accepted risks and all unasked decisions from the ledger. Rejected → back to step 3 or 4 with the reason as a `Ruling:`.

## Step 6 · Release and study

1. DevOps on: `devops-release` (version, CHANGELOG, `release.mjs verify`, tag, notes; the only release path, rule 10); prod deploy only after user confirmation, then `devops-monitor`. DevOps off: owner steps listed in the done report.
2. `pm-case-study retro <slug>` when its trigger fired (L always); candidates → suggest `pm-evolve scan`.
3. `set_status.sh <file> done` on SRS, design (when present), plan and run report; `archive_run.sh <slug> --apply` ([run-state.md](run-state.md#archive)); print the mandatory `### Done` block.

## Short flow (S)

- Step 1: no BA unless a rule, field or state is open; plan is ≤3 lines (intent · files · verify); Tester and DevOps default to off; Gate 1 approves the plan. The run report is short: no DAG figure for a single task.
- Step 3: one dev task (`dev-implement`) → verify & merge (step 3.3) → parallel 2-axis `dev-review` (block lines only); Tester and DevOps only if switched on.
- Step 4: `patch` / `defer` / `reject` only; anything else ratchets the run to M.
- Step 5: the docs pass runs as for M / L (one dev subagent or `DOCS` pane); Gate 2 may be the done report itself
  when agreed at Gate 1, and it still shows the check result.
- Step 6 unchanged.
