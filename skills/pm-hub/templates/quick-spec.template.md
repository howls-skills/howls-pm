---
title: <feature title>
type: feature | bug | refactor
size: M
created: <yyyy-mm-dd>
status: draft | approved | in-progress | in-review | done
baseline_commit: <sha after approval>
review_loop: 0
---
# Quick spec: <slug>

> Written inside Plan mode; persisted to `.howl/ba/specs/<slug>.md` after approval. ≤60 lines. Delete the `>` lines.
> Intent, Problem, Approach and Boundaries are prose for a reader outside the session.

<!-- frozen-after-approval: start -->
## Intent

One complete sentence: who needs what, and why now. The user's words, not the implementation.

## Problem

≤3 sentences: current behaviour, expected behaviour, evidence (`file:line`, screenshot name, error text).

## Approach

≤5 sentences: the minimal change that satisfies the intent; name the YAGNI rung it stops at.

## Boundaries

- **Always**: <behaviour that must keep holding>
- **Ask first**: <changes that need a decision before doing them>
- **Never**: <explicitly out of scope, e.g. no schema change>
- **Source**: <doc section / mockup / the user's words justifying every field, label or rule touched>
<!-- frozen-after-approval: end -->

## Diagnosis

> `type: bug` only; delete otherwise. Paste the `dev-debug` diagnosis. Task 1 below is its regression test.

## I/O matrix

| Input (endpoint / event / prop) | Role | Output (status / body / UI state) | Test |
| --- | --- | --- | --- |
| <row per behaviour> | | | |

## Code map

| Concern | File | Note |
| --- | --- | --- |
| <layer> | `<path>` | existing / new |

## Tasks

| # | Task | Test (written first) | Files |
| --- | --- | --- | --- |
| 1 | <one behaviour> | `<test id>` | <files> |

## Acceptance criteria

- Given <state>, when <action by role>, then <observable result>.
- <≤8 rows; every row maps to ≥1 test or a `pending` reason>

## Verification

- Unit: `<exact test command>`
- Static: lint, typecheck, build (commands per `.howl/config.yaml` or the repo)

## Change log

| Date | Section | Change | Reason (finding id / ruling) |
| --- | --- | --- | --- |
