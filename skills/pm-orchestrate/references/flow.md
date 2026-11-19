# Flow

Load for every run. One run = recall → analyse → Gate 1 → parallel build and test → fix loop → Gate 2 → release
and study. Roles and their boundaries: SKILL.md `## Roles`. A missing role skill uses the SKILL.md fallback.

## Step 0 · Recall and size

1. Dirty tree → one warning line, continue.
2. Open ledgers in `.howl/pm/runs/` (never `runs/done/`) → resume ritual of [run-state.md](run-state.md); do not
   re-plan. No ledger but `status: draft` documents for this slug under `.howl/ba/` or `.howl/pm/plans/` → an
   earlier run stopped before Gate 1: reuse them, write only what is missing in step 1, go to Gate 1.
   `.howl/pm/deferred.md` entries with a `part:` whose plan row is still `todo` → list them as next parts.
3. `pm-case-study recall <intent>` (≤5 cases) → keep the hits in view for the whole run.
4. The codebase map is missing or stale → `dev-codemap` before planning.
   No `<!-- howl:context -->` block in `AGENTS.md` → suggest `pm-init context` once (one line); never auto-run it.
5. Clarify, before anything is written. Facts are yours to find (repo, docs, codebase map, an Explore agent); only
   decisions go to the user. Take a first size from the SKILL.md table (step 6 fixes it once the answers are in).
   It looks M / L: read the code the request touches, then list every decision you can already see (roles and
   permissions, delete behaviour, states, limits, what a screen shows and filters, edge cases the request leaves
   open). It looks S: only a decision that changes the size or the split. Ask them as one numbered list in the
   same message as the executor question (0.7): one stop for the user. Each question carries
   `Recommended: <answer> — <reason>` and is worded so "yes" accepts it. Unanswered after one re-ask → apply the
   recommendation and record a `Ruling:`. The answers are decided input for the SRS and the design; Gate 1 carries
   only the questions that writing the documents raised. Several independent goals → offer to split; extras go to
   `deferred.md`.
6. Size per the SKILL.md table; confirm the feature slug (kebab-case).
7. Executor question (every run, every size; no default, no silent fallback; a resumed run keeps the ledger's
   `executor`). Ask ONE question, `executor: subagents | pm-orca | pm-herdr (deprecated)`, marking an unavailable
   one with what is missing and refusing it until that is fixed:
   - `subagents`: always available.
   - `pm-orca`: a listed skill name ends in `pm-orca`, `orca status --json` reports `runtime.reachable: true`
     (CLI off PATH on macOS: `/Applications/Orca.app/Contents/Resources/bin/orca`) and the root pane runs claude.
   - `pm-herdr`: `printenv HERDR_ENV` is `1` and a listed skill name ends in `pm-herdr`. Chosen → rename the pane
     before step 1: `herdr pane rename "$HERDR_PANE_ID" "pm - <provider> <your model> - <account>"`.

   The request already names the executor → that is the answer; still check availability. What a pane executor
   takes over: [delegation.md](delegation.md#pane-executors).

## Step 1 · Analyse (BA) and split (PM)

- **BA**: `ba-srs` (read an existing SRS or write one) then `ba-design` (modules, API conventions, test seams, ADRs), both
  `status: draft`, from the step 0.5 answers. Who writes them:
  - `subagents` (`pm-herdr`: its BA pane): a BA subagent, M in one brief, L in two (the SRS is checked before the design starts). The PM
    checks a draft against the request and the answers once and sends everything back as one list, at most once;
    what is still open after that round becomes a Gate 1 question, never a third round.
  - `pm-orca`: the root pane itself, holding the BA role with the BA skills loaded (no pane, no brief, no
    send-back round); a point it cannot settle from the request, the answers or the code becomes a Gate 1 question.

  A feature with new or changed screens → `ba-ui` adds to `.howl/ba/DESIGN.md` only the tokens, components
  and screen patterns this feature uses (`ba-ui` missing → skip, SKILL.md fallback); the diff is approved at
  Gate 1. A request carrying an error or a regression gets the reproduction and the suspected area in the SRS
  input; the root cause belongs to `dev-bugfix`.
- **PM**: the task plan from [../templates/plan.template.md](../templates/plan.template.md), cut into vertical
  slices. A task is one narrow, complete path through every layer its behaviour crosses (schema → logic →
  interface → test); it ends in one observable behaviour and one `Verify` command that can fail, and fits one fresh
  worker context ([delegation.md](delegation.md): a brief over 30 lines is two tasks). A layer-only task needs a reason
  (`layer-only:`, step 2): a wide mechanical refactor cut as expand → migrate → contract tasks, or a behaviour that
  lives in one layer. Each task carries owner role, tier,
  wave, dependencies, the files the design names and the SRS rows it satisfies; the dependency graph decides waves
  (tasks in one wave share no file).
  - More than ~8 tasks → `## Parts`; part 1 is the most important self-contained slice.
- Optional exploration: 1–4 `sonnet` Explore agents with fixed scopes
  ([delegation.md](delegation.md#invariants)), kept in the plan's `## Code map` with `explored_at: <sha>`.

## Step 2 · Gate 1

The drafts are on disk before Plan mode starts: SRS and design with `status: draft`, the `DESIGN.md` additions
as an uncommitted diff. Slice check, row by row, before Plan mode: a task's `Files` reach every layer its behaviour
crosses. A row that stays in one layer is cut again, or carries `layer-only: <reason>` in its Behaviour cell (the
step 1 refactor exception, or a behaviour that really lives in one layer) and is listed in the Gate 1 block.
`EnterPlanMode` with the `Gate 1` block of [format.md](format.md#gate-1): links to the SRS
and design drafts, the `DESIGN.md` diff (when `ba-ui` ran), the task plan, the team switches and the decision
questions (the SRS's Open questions, then the plan's) renumbered as one list, each with its `Recommended:` answer.

- `tester: off | happy | normal | carefully`: `.howls-tester.json` `level` when set; otherwise by risk. `happy`
  is the default; `normal` when the SRS has a state machine or an approval flow, a role × action matrix, money or
  data that cannot be restored, or input from outside the system; `carefully` only when the user asks. Name the
  SRS section behind a level above `happy` in the Gate 1 block. Propose `off` when nothing can be tested blackbox
  (a library, a script, a dev tool with no running app or API).
- `devops: on | off`: on when `.howl/config.yaml` has `envs:`. `executor`: as chosen in step 0.

`ExitPlanMode` = approval; a question left unanswered takes its recommendation, recorded as a `Ruling:`. Rejected →
revise the drafts in place.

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
  3. `dev-implement` (mode `deferred` by default), tests at the design's seams, closed by its C1 gate and the
     task's `Verify` command.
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
   Same row reopened twice → a fresh dev one tier up, the batch history verbatim.

Tester off: the loop runs on `dev-review` findings only.

## Step 5 · Gate 2 (acceptance)

`dev-review check` green on the final commit of `feat/<slug>` (every run), then `tester-report` (Tester off: that
check is the acceptance) → one question to the user with the verdict, open bugs, `wontdo` rows with their reasons, and accepted risks. Rejected → back to step 3
or 4 with the reason as a `Ruling:`.

## Step 6 · Release and study

1. `dev-docs`: changelog bullets for user-visible changes (ledger `changelog:`; rule 10).
2. DevOps on: `devops-release` (version, CHANGELOG, tag, notes); prod deploy only after the user confirms, then
   `devops-monitor`. DevOps off: owner steps listed in the done report.
3. `pm-case-study retro <slug>` when its trigger fired (L always); candidates → suggest `pm-evolve scan`.
4. SRS, design and plan `status: done` (split: only the plan's `## Parts` row until the last part); archive the
   ledger per [run-state.md](run-state.md#archive); print `### Done`.

## Short flow (S)

- Step 1: no BA unless a rule, field or state is open; the plan is ≤3 lines (intent · files · verify); Tester and
  DevOps default to off; Gate 1 approves the plan.
- Step 3 is one dev task: `dev-implement` → `dev-review` by a separate agent; Tester and DevOps only if switched on.
- Step 4 uses `patch` / `defer` / `reject` only; anything else ratchets the run to M.
- Steps 5–6 unchanged (Gate 2 may be the done report itself when the user said so at Gate 1).
