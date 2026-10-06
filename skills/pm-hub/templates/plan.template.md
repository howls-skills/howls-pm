---
spec: .howl/ba/specs/<slug>.md
status: draft | approved | in-progress | done
created: <yyyy-mm-dd>
---
# Plan: <slug>

**Goal**: <one sentence copied from the spec Intent>
**Constraints**: test-first (`dev-tdd`) · test cases `.howl/ba/test-cases/<slug>.md` written before task 1 ·
hub repo constraints · principles

> No placeholders after approval: every task names real files, a real test name and the exact test command.
> "TBD", "etc.", "similar to task 1" are rejected by the gate.

## Tasks

### Task 1 · <behaviour, imperative> — spec §<n> · layer <storage | domain | api | ui | config>

Files: `<path>` (new | edit) · Owner: main | agent-<n> (`<model>`)

1. Write failing test `<test id>` asserting <behaviour> (`TC-n`).
2. Run `<exact command>` → expect FAIL for the missing feature, not a compile error of the test itself.
3. Minimal implementation in `<file>` that makes only this test pass.
4. Run `<exact command>` → expect PASS.
5. Ledger line: `task 1 · done · TC-n` with the evidence and files as sub-bullets.

### Task 2 · …

## Parts

> Only when the run is split (more than ~8 tasks). Part 1 is the most important self-contained slice; later parts
> follow dependency order. One run per part; this table is the single owner of part status.

| Part | Tasks | Status | Ledger |
| --- | --- | --- | --- |
| 1 | 1, 2 | todo \| doing \| done <yyyy-mm-dd> | `<slug>` |
| 2 | 3, 4 | todo | `<slug>-p2` |

## Code map

> `file:line` lines from the Explore agents, reused by later parts while fresh: `git log --oneline
> <explored_at>..HEAD` ≤30 commits and every file below still exists.

explored_at: <sha>

- `<path>:<line>` — <what lives there, one line>

## Delegation

| Task | Disjoint from | Agent / model | Reason |
| --- | --- | --- | --- |
| 2, 3 | 1 | agent-1 `opus`, agent-2 `opus` | different files, no shared contract |

## Verification

- Before task 1: test cases written by `ba-test-cases` (M/L).
- After the last task: `dev-verify review` by a separate agent → classify findings.
- Step 5: one lint / typecheck / build / test pass; every acceptance row has a test or a `pending` reason.

## Open questions

- <question> → default if unanswered: <default> (becomes a `Ruling:` after approval)
