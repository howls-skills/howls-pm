---
srs: .howl/ba/srs/<slug>.md
design: .howl/ba/design/<slug>.md
status: draft | approved | in-progress | done
created: <yyyy-mm-dd>
---
# Task plan: <slug>

**Goal**: <one sentence copied from the SRS intent>
**Constraints**: role boundaries (pm-orchestrate `## Roles`) · repo constraints · principles

> Written by the PM. No placeholders after Gate 1: every task names real files from the design and real SRS rows.
> How a task is coded and tested is the dev's task plan (`dev-implement`), not this file.

## Team

tester: off | happy | normal | carefully · devops: on | off · executor: subagents | pm-herdr · battle: yes | no

## Tasks

| Task | Behaviour (imperative) | SRS rows | Design § | Files | Tier | Wave | Depends on |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T-01 | <one behaviour> | <FR-n, AC-n> | §<n> | `<path>` | easy \| medium \| hard | 1 | — |
| T-02 | … | … | … | … | … | 2 | T-01 |

- Tasks in one wave share no file; a later wave starts when the contract it consumes is merged.
- Features (for the tester's `ready` marks): `<feature>` = T-01, T-02 · `<feature>` = T-03.

## Parts

> Only when the run is split (more than ~8 tasks). Part 1 is the most important self-contained slice; later parts
> follow dependency order. One run per part; this table is the single owner of part status.

| Part | Tasks | Status | Ledger |
| --- | --- | --- | --- |
| 1 | T-01, T-02 | todo \| doing \| done <yyyy-mm-dd> | `<slug>` |
| 2 | T-03, T-04 | todo | `<slug>-p2` |

## Code map

> `file:line` lines from the Explore agents, reused by later parts while fresh: `git log --oneline
> <explored_at>..HEAD` ≤30 commits and every file below still exists.

explored_at: <sha>

- `<path>:<line>` — <what lives there, one line>

## Open questions

- <question> → default if unanswered: <default> (becomes a `Ruling:` after Gate 1)
