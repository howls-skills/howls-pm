---
srs: .howl/ba/srs/<slug>.html
design: .howl/ba/design/<slug>.html   # omit or write `none` for M / single-module CRUD with inline seams in SRS
status: draft | approved | in-progress | done
created: <yyyy-mm-dd>
---
# Task plan: <slug>

**Goal**: <one sentence copied from the SRS intent>
**Context**: <path to shared context.md>
**Constraints**: role boundaries (pm-orchestrate `## Roles`) · repo constraints · principles

> Written by the PM. No placeholders after Gate 1: every task names real files and real SRS rows.
> Tasks form a **Frontier DAG** cut into vertical slices (flow.md step 1): one observable behaviour, one fast targeted `Verify` command that can fail.
> A single-layer task starts its Behaviour cell with `layer-only: <reason>` (flow.md step 2).

## Team

tester: off | happy | normal | carefully · devops: on | off · executor: subagents | pm-herdr | pm-orca

## Tasks

| Task | Behaviour (imperative) | SRS rows | Design § | Files | Verify (targeted) | Tier | Depends on |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T-01 | <one vertical slice> | <FR-n, AC-n> | §<n> | `<path>` | `<targeted test cmd>` | easy \| medium \| hard | — |
| T-02 | … | … | … | … | … | … | T-01 |

- Tier: the table of `references/delegation.md`.
- Frontier DAG dispatch: any task whose `Depends on` are all `done` and whose `Files` do not overlap a `doing` task dispatches immediately (up to concurrency limit); no wave barrier.
- Features (for the tester's `ready` marks): `<feature>` = T-01, T-02 · `<feature>` = T-03.

## Parts

> Only when the run is split (more than ~8 tasks). Part 1 is the most important self-contained slice; later parts follow dependency order.

| Part | Tasks | Status | Ledger |
| --- | --- | --- | --- |
| 1 | T-01, T-02 | todo \| doing \| done <yyyy-mm-dd> | `<slug>` |
| 2 | T-03, T-04 | todo | `<slug>-p2` |

## Code map

> Summary pointers from `context.md`, reused by later parts while fresh: `git log --oneline <explored_at>..HEAD` ≤30 commits and cited files still exist.

explored_at: <sha>

- `<path>:<line>` — <what lives there, one line>

## Open questions

> Decisions only; facts are looked up, never asked. Unanswered at Gate 1 → the recommendation becomes a `Ruling:`.

1. <question worded so "yes" accepts the recommendation>? Recommended: <answer> — <reason>
