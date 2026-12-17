# Run state

Load when a ledger is written, when a session starts with `.howl/pm/runs/*.md` present, when a run ends or when the
user pauses. `<SKILL_DIR>` = the `pm-orchestrate` skill directory. Single owner of task states, the resume ritual, the handoff, the archive and `deferred.md`. `.howl/pm/runs/`
holds only ledger `.md` files (plus `done/`); any side files for a run (such as `context.md`, pasted tickets, `.status`)
go inside `.howl/pm/runs/<slug>/`. The ledger template:
[../templates/run-ledger.template.md](../templates/run-ledger.template.md).

## Task states

| State | Written when |
| --- | --- |
| `todo` | the task is copied from the plan at persist |
| `doing (<owner>)` | before the brief goes out, never after; owner `main`, `agent-<n> (<model>)` or a pane (`pm-orca` / `pm-herdr`) |
| `done` | merged, with same-run evidence, after the role's return is verified |
| `blocked: <why>` | missing decision, broken runner or failed dependency |

Feature lines in `## Features`: `- <feature> · building | ready (<deploy id or local>) | accepted`; the tester picks
up only `ready` features. Batch lines in `## Batches` follow [format.md](format.md); batch formats:
[handoff.md](handoff.md).

- `task:`, `next:` and `updated:` are rewritten at every transition; `next:` is never left stale.
- The first task line that is not `done` is the resume point.
- A `done` line never regresses silently: rework sets it back to `doing` and adds an `## Evidence` line naming the
  failing test.

## Resume ritual

Fixed order, before any new work:

1. `bash <SKILL_DIR>/scripts/resume_check.sh <slug>` — tree state, commits landed since `baseline_commit`, the first
   task not `done`, and the artifact cross-check (artifacts win over the header: SRS/design (`.html`, or `.md` of an older run) → 1, plan `approved` or a
   `done` task → 3, this run's bug batch → 4, `changelog:` not `pending` (docs pass done) → 5, a Gate 2 answer in `## Rulings` or a
   tester report named in the ledger → 6). Its last line decides:
   - `resume: ok` → go on.
   - `resume: ledger corrected from <old> to <new>` (exit 1) → set `step:`, then `task:` and `next:` from the
     artifacts, and copy that line to `## Evidence`.
   - `resume: closed` (exit 1) → a closed run never archived: archive it (below), add `closed: <slug>` to the Resume
     block, then handle the actual request.
   - exit 2 (an older ledger without a numeric `step:`) → read its header by hand.
2. Read only the ledger header, `## Handoff` and `## Rulings` ([../SKILL.md#references-to-load](../SKILL.md#references-to-load); skip completed history).
3. Print `### Resume — <slug>` with `step`, `task n/m`, `next`, and any deferred parts.
4. Continue at `next:` (section loading: [../SKILL.md#references-to-load](../SKILL.md#references-to-load)). Never re-plan an approved run unless the one-way ratchet fires.

## Pause and handoff

The user says pause / stop / handoff / dừng:

1. Mark the current task `doing (<owner>)`, or `blocked: <why>`.
2. Overwrite `## Handoff`: `stopped at`, `tree` (clean | dirty), `next`, `watch out`.
3. Rewrite `next:` and `updated:`, print `### Handoff — <slug>`.
4. Offer a WIP commit in one question; never commit unasked.

## Archive

Mandatory at the end of every run (before printing `### Done`), and for any closed ledger found on resume. Never delete a
ledger. One command does all three steps (header `step: done` · `finished:` · `next: none` · `updated:`; move to
`.howl/pm/runs/done/` with its `<slug>/` folder, `git mv` when tracked; one line at the top of `done/INDEX.md`
`- <yyyy-mm-dd> · <slug> · <size> · <n> tasks · <intent>`):

`bash <SKILL_DIR>/scripts/archive_run.sh <slug> --apply` (intent from the plan's `**Goal**`; none → `--intent "<one line>"`).
Without `--apply` it only prints the three changes. The run report `.howl/pm/reports/<slug>.html` and its `.assets/` stay where they are. Exit 1 = `done/<slug>` already exists → ask the user.

## deferred.md

`.howl/pm/deferred.md` holds work that is real but not this run's: split goals, `defer` findings, later parts. One
entry per item, newest last:

```text
## <slug-or-title>
- source: <run slug | finding file:line | user>
- part: <n of m>            # only for a later part of a split plan
- plan: .howl/pm/plans/<slug>.md   # only with part
- summary: <one complete sentence>
```

A started item is removed from the file when its run is archived.

## Not a source of truth

In-session task tools (`TaskCreate`, `TodoWrite`) may mirror the ledger inside one session; they never replace it.
The ledger is markdown in git so another tool or a colleague resumes from the same file.
