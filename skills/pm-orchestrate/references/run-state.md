# Run state

Load when a ledger is written, when a session starts with `.howl/pm/runs/*.md` present, when a run ends or when the
user pauses. Single owner of task states, the resume ritual, the handoff, the archive and `deferred.md`. `.howl/pm/runs/`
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

1. `git status`, then `git log --oneline <baseline_commit>..HEAD` — what the previous session landed.
2. Read only the ledger header (including `next:`), the first task not `done`, `## Handoff` and `## Rulings` (targeted reads; never load completed history or dump whole files).
   - `step: done` means a closed run that was never archived: archive it, add `closed: <slug>` to the Resume block,
     then handle the actual request.
3. Artifact cross-check: artifacts win over the header.

   | Artifact on disk | Step is at least |
   | --- | --- |
   | `.howl/ba/srs/<slug>.md` or `.howl/ba/design/<slug>.md` (`draft`; no ledger yet: flow.md step 0.2) | 1 |
   | `.howl/pm/plans/<slug>.md` `status: approved` | 3 |
   | any task line `done` | 3 |
   | any `.howl/tester/batches/bug-*.md` for this run | 4 |
   | a `tester-report` acceptance file, or the user's Gate 2 answer in `## Rulings` | 6 |
   | `changelog:` not `pending` | 6 |

   Mismatch → correct `step:`, `task:`, `next:` and add `resume: ledger corrected from <old> to <new>` to Evidence.
4. Print `### Resume — <slug>` with `step`, `task n/m`, `next`, and any deferred parts.
5. Load only the reference `##` section needed for `next:` — never `cat` whole reference files, templates or executor scripts into context — and continue at `next:`. Never re-plan an approved run unless the one-way ratchet fires.

## Pause and handoff

The user says pause / stop / handoff / dừng:

1. Mark the current task `doing (<owner>)`, or `blocked: <why>`.
2. Overwrite `## Handoff`: `stopped at`, `tree` (clean | dirty), `next`, `watch out`.
3. Rewrite `next:` and `updated:`, print `### Handoff — <slug>`.
4. Offer a WIP commit in one question; never commit unasked.

## Archive

Mandatory at the end of every run (before printing `### Done`), and for any closed ledger found on resume. Never delete a
ledger; all three steps execute together:

1. Header: `step: done`, `finished: <yyyy-mm-dd hh:mm>`, `next: none`, `updated:`.
2. Move `.howl/pm/runs/<slug>.md` → `.howl/pm/runs/done/<slug>.md` (and `.howl/pm/runs/<slug>/` when present; `git mv` when tracked).
3. Insert one line at the **top** of `.howl/pm/runs/done/INDEX.md` (create it when missing):
   `- <yyyy-mm-dd> · <slug> · <size> · <n> tasks · <intent, one line>`.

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
