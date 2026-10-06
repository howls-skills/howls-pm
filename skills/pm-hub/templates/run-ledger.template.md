# Run: <slug> · <size> · <flow>
started: <yyyy-mm-dd hh:mm> · part: <n of m | none>
finished: <yyyy-mm-dd hh:mm>
baseline_commit: <sha at approval>
step: 0 recall | 1 clarify | 2 plan | 2b tests | 3 build | 4 review | 5 verify | 6 study | done
task: <n of m | none>
next: <one imperative line — the very next action, rewritten at every transition>
updated: <yyyy-mm-dd hh:mm> · <tool or human>
changelog: pending | <n bullets> | none (<why invisible>)
spec: .howl/ba/specs/<slug>.md · plan: .howl/pm/plans/<slug>.md
tests: .howl/ba/test-cases/<slug>.md (M/L) · recall: <case ids | none>

> `finished` is written by the archive step only, then the file moves to `.howl/pm/runs/done/`.
> States, resume, handoff and archive: pm-hub `references/run-state.md`.

## Tasks
> `- task <n> · <todo | doing (<owner>) | done | blocked: <why>> · <TC ids | no logic>`; evidence and files are
> sub-bullets, one item each.
- task 1 · done · TC-1..2
  - evidence: RED → GREEN `<test id>`
  - files: `<path>`
- task 2 · doing (agent-1 (opus)) · TC-3
  - files: `<path>`

## Handoff
> Optional, ≤5 lines, overwritten not appended.
- stopped at: <step · task n>
- tree: clean | dirty
- next: <same as the `next:` key>
- watch out: <the trap the next session would fall into, one complete sentence>

## Rulings
- Ruling: <what was decided, one sentence>
  - why: <one or two sentences>
  - cost if wrong: <one sentence>

## Evidence
- <cmd> exit <code> · <n passed / n failed> · <yyyy-mm-dd hh:mm>
- review round <n>: block <n> should <n> · <class per finding>
