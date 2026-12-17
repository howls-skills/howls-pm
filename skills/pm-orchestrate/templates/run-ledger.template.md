# Run: <slug> · <size> · <flow>
started: <yyyy-mm-dd hh:mm> · part: <n of m | none>
finished: <yyyy-mm-dd hh:mm>
baseline_commit: <sha at Gate 1>
step: 0 recall | 1 analyse | 2 gate1 | 3 build | 4 fix | 5 gate2 | 6 release | done
task: <n of m | none>
next: <one imperative line — the very next action, rewritten at every transition>
updated: <yyyy-mm-dd hh:mm> · <tool or human>
changelog: pending | <n bullets> · check ok | <n bullets> · no wiki
srs: .howl/ba/srs/<slug>.html · design: .howl/ba/design/<slug>.html · plan: .howl/pm/plans/<slug>.md
report: .howl/pm/reports/<slug>.html
team: tester <off | happy | normal | carefully> · devops <on | off> · executor <subagents | pm-herdr | pm-orca>
recall: <case ids | none> · fallback: <roles | none>

> `finished` is written by the archive step only, then the file moves to `.howl/pm/runs/done/` and `.howl/pm/runs/done/INDEX.md` gets one line at the top.
> States, resume, handoff and archive: pm-orchestrate `references/run-state.md`.

## Tasks
> `- task <n> · <todo | doing (<owner>) | done | blocked: <why>> · <SRS rows | no logic>`; evidence and files are
> sub-bullets, one item each.
- task 1 · done · FR-1, AC-1..2
  - evidence: `<test cmd>` exit 0 · C1 92% · review block 0
  - files: `<path>`
- task 2 · doing (agent-1 (opus)) · FR-2
  - files: `<path>`

## Features
- <feature> · building | ready (<deploy id | local: <run command>>) | accepted

## Batches
- bug-01 → <dev owner> · fix-01 → tester · open 0 · verified 3 · reopened 0

## Handoff
> Optional, ≤5 lines, overwritten not appended.
- stopped at: <step · task n>
- tree: clean | dirty
- next: <same as the `next:` key>
- watch out: <the trap the next session would fall into, one complete sentence>

## Rulings
> One entry per ruling or worker unasked decision (listed at Gate 2), shape: pm-orchestrate `references/format.md` § Rulings.

## Evidence
- <cmd> exit <code> · <n passed / n failed> · <yyyy-mm-dd hh:mm>
- review round <n>: block <n> nit <n> · <class per finding>
