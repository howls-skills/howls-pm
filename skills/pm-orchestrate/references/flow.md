# Flow

Load for every run. One run = recall → analyse → Gate 1 → parallel build and test → fix loop → Gate 2 → release
and study. Roles and their boundaries: SKILL.md `## Roles`. A missing role skill uses the SKILL.md fallback.

## Step 0 · Recall and size

1. Dirty tree → one warning line, continue.
2. Open ledgers in `.howl/pm/runs/` (never `runs/done/`) → resume ritual of [run-state.md](run-state.md); do not
   re-plan. `.howl/pm/deferred.md` entries with a `part:` whose plan row is still `todo` → list them as next parts.
3. `pm-case-study recall <intent>` (≤5 cases) → keep the hits in view for the whole run.
4. The codebase map is missing or stale → `dev-codemap` before planning.
   No `<!-- howl:context -->` block in `AGENTS.md` → suggest `pm-init context` once (one line); never auto-run it.
5. Clarify: ask only what changes the plan, as one numbered list. Unanswered after one re-ask → apply the stated
   default and record a `Ruling:`. Several independent goals → offer to split; extras go to `deferred.md`.
6. Size per the SKILL.md table; confirm the feature slug (kebab-case).
7. Executor question (every run, every size; never skip, never pick for the user). Check availability first:
   - `subagents`: always available.
   - `pm-herdr (deprecated)`: `printenv HERDR_ENV` is `1` and a skill name ending in `pm-herdr` is listed (it may
     carry a plugin prefix, e.g. `howls-herdr:pm-herdr`).
   - `pm-orca`: a skill name ending in `pm-orca` is listed, `orca status --json` reports `runtime.reachable: true`
     (CLI off PATH on macOS: `/Applications/Orca.app/Contents/Resources/bin/orca`) and the root pane runs claude.

   Then ask ONE question: `executor: subagents | pm-herdr | pm-orca`. List all three; mark an unavailable one with
   what is missing (`HERDR_ENV unset: run inside herdr`, `pm-herdr not installed`, `pm-orca not installed`,
   `Orca not running`) and do not accept it until that is fixed. No default, no silent fallback; the answer applies
   from step 1 ([delegation.md](delegation.md#herdr)). A resumed run keeps the `executor` already in its ledger.
   The user already named the executor in this request (invoked `pm-herdr` / `pm-orca`, or said which to use) →
   that is the answer; still run the availability check and report a missing piece.
   - `pm-herdr` chosen → rename the current pane right away, before step 1:
     `herdr pane rename "$HERDR_PANE_ID" "pm - <provider> <your model> - <account>"` (pm-herdr label format).
   - `pm-herdr` or `pm-orca` chosen → workers run agy > codex > claude for every role and task, switching provider
     only when every account of the current one is out of quota (the skill's `providers.md`).

## Step 1 · Analyse (BA) and split (PM)

- **BA**: `ba-srs` (read an existing SRS or write one) then `ba-design` (modules, API conventions, ADRs), both
  `status: draft`. A feature with new or changed screens → `ba-ui` adds to `.howl/ba/DESIGN.md` only the tokens, components
  and screen patterns this feature uses (`ba-ui` missing → skip, SKILL.md fallback); the diff is approved at
  Gate 1. A request carrying an error or a regression gets the reproduction and the suspected area in the SRS
  input; the root cause belongs to `dev-bugfix`.
- **PM**: the task plan from [../templates/plan.template.md](../templates/plan.template.md): tasks taken from the
  design, each with owner role, tier, wave, dependencies, the files the design names and the SRS rows it satisfies;
  the dependency graph decides waves (tasks in one wave share no file).
  - More than ~8 tasks → `## Parts`; part 1 is the most important self-contained slice.
- Optional exploration: 1–4 `sonnet` Explore agents with fixed scopes returning `file:line` lines
  ([delegation.md](delegation.md)), kept in the plan's `## Code map` with `explored_at: <sha>`.
- **S**: no BA step unless a rule, field or state is open; the plan is ≤3 lines (intent · files · test) and Tester
  and DevOps default to off.

## Step 2 · Gate 1

`EnterPlanMode` with a summary linking the SRS and design drafts, the `DESIGN.md` diff (when `ba-ui` ran), the task
plan, and the team switches: `tester: off | happy | normal | carefully` (M/L default `normal`, or `.howls-tester.json` `level`), `devops: on | off`
(on when `.howl/config.yaml` has `envs:`), `executor` as chosen in step 0. `ExitPlanMode` = approval.

After approval, before any code: SRS, design and plan → `status: approved`; ledger →
`.howl/pm/runs/<slug>.md` ([../templates/run-ledger.template.md](../templates/run-ledger.template.md)) with
`baseline_commit`; later parts → `deferred.md`. The SRS entity, field, state, role and rule sections are
human-owned from here: changing one needs a new Gate 1 for that section.

## Step 3 · Build and test, in parallel

Three tracks start together; the PM routes between them and never blocks one track on another without a dependency.

- **DevOps** (when on): `devops-pipeline` (lint/build/unit + C1 gate) and `devops-deploy` for the test environment.
- **Dev**, per task in wave order (disjoint tasks fan out, [delegation.md](delegation.md)):
  1. Ledger `doing (<owner>)` before the brief goes out.
  2. The dev writes the task plan (`dev-implement`); the PM approves it against the task plan and the design.
  3. `dev-implement` (mode `deferred` by default: tests written first, run once at the task-end gate): unit
     tests, C1 ≥ 90% on the source files the task touched (statement-only tools: `C1: statement-only`).
  4. Another dev runs `dev-review`; findings route through the PM (classes below).
  5. The PM merges the task branch into `feat/<slug>` (task base = the commit of `feat/<slug>` when the PM handed
     out the task brief), then `devops-deploy` to test + `devops-monitor` (DevOps off: the PM writes the local run
     command in the ledger). A feature whose tasks are all merged and deployed → ledger `ready`.
  6. A dev that finished its tasks takes no new scope; a later bug batch goes to a fresh brief.
- **Tester** (when on): `tester-testcase` from the approved SRS at the Gate 1 level (never from code), then
  `tester-run` on each `ready` feature, results written case by case, bugs grouped into a batch
  ([handoff.md](handoff.md)). Several modules → one tester per module, one checklist file each.

Review finding classes, decided by the PM before any code changes:

| Class | Meaning | Action |
| --- | --- | --- |
| `intent_gap` | Code matches the SRS but not what the user meant | Back to Gate 1 for that section |
| `bad_spec` | SRS or design is wrong or contradictory | Route to BA, re-approve the section, redo affected tasks |
| `patch` | Code deviates from the SRS or design | Same dev fixes it now, same task |
| `defer` | Real but out of scope | `.howl/pm/deferred.md`; named in the done report |
| `reject` | Finding is wrong | One-line reason in the ledger |

Spec loopback cap: ≤2 `intent_gap` / `bad_spec` per run; over → stop, show the history, ask. The `patch` loop has
its own breaker ([delegation.md](delegation.md#fix-loop-breaker)).

## Step 4 · Fix loop

Starts when every dev task is merged and the first bug batch exists:

1. The PM checks the bug batch, assigns each row to the dev who owns the module, and sends the batch path.
2. `dev-bugfix batch <bug-NN>` fixes each row with a regression unit test and writes the fix batch.
3. The PM forwards the fix batch to the tester: `tester-run retest <fix-NN>`; rows go `verified` or `reopened`.
4. Repeat until no `block` row is open or the user accepts the remaining rows (a `Ruling:` per accepted row).
   A `wontdo` fix row (not a bug / will not fix, reason in `Root cause`) closes the row without a retest and never
   blocks the loop or Gate 2.
   Same row reopened twice → a fresh dev on a stronger model, the batch history verbatim.

Tester off: the loop runs on `dev-review` findings only.

## Step 5 · Gate 2 (acceptance)

`tester-report` (Tester off: the final `dev-review check` — lint, typecheck, build, unit and C1) → one question to the
user with the verdict, open bugs, `wontdo` rows with their reasons, and accepted risks. Rejected → back to step 3
or 4 with the reason as a `Ruling:`.

## Step 6 · Release and study

1. `dev-docs`: CHANGELOG `[Unreleased]` bullets for user-visible changes (ledger `changelog:`).
2. DevOps on: `devops-release` (version, CHANGELOG, tag, notes); prod deploy only after the user confirms, then
   `devops-monitor`. DevOps off: owner steps listed in the done report.
3. `pm-case-study retro <slug>` when its trigger fired (L always); candidates → suggest `pm-evolve scan`.
4. SRS, design and plan `status: done` (split: only the plan's `## Parts` row until the last part); archive the
   ledger per [run-state.md](run-state.md#archive); print `### Done`.

## Short flow (S)

- Step 1 is the ≤3-line plan; no BA unless needed; Gate 1 approves the plan.
- Step 3 is one dev task: `dev-implement` → `dev-review` by a separate agent; Tester and DevOps only if switched on.
- Step 4 uses `patch` / `defer` / `reject` only; anything else ratchets the run to M.
- Steps 5–6 unchanged (Gate 2 may be the done report itself when the user said so at Gate 1).
