# Delegation

Load when a run has ≥2 disjoint tasks, needs a reviewer, fans out Explore agents or uses a pane executor. Single
owner of the tiers, the worker brief and the stop reasons, for every executor. The main session owns Plan mode,
the ledger and every ruling; workers never call `EnterPlanMode`. Every worker is briefed as exactly one role
(SKILL.md `## Roles`), loads that role's skill and works from the brief alone: a subagent starts with a fresh
context; a reused pane may still hold its own, and the brief never relies on it. A delegated task is marked
`doing (agent-<n> (<model>))` before the brief goes out and `done` only after its return is verified (rule 4).

## When and to whom

- Fan out only independent work: read-only exploration, disjoint-file tasks, parallel reviewers. ≤5 agents at once.
- Never two writers on one file; never fan out coupled tasks (shared contract, shared file, ordered migrations).
- Don't delegate what one tool call answers. A task that needs more than a 30-line brief is two tasks.
- Reviewer ≠ implementer, at ≥ the implementer's tier.

| Tier | Work | Subagent model |
| --- | --- | --- |
| `easy` | Small and mechanical: locate, rename, typo, grep report, Explore scopes | `sonnet` |
| `medium` | One plan task with its tests, a bug fix, a multi-file refactor: new logic inside one module or with an existing pattern | `opus` |
| `hard` | Cross-module, data model, public API, security, concurrency, an algorithm with no pattern in the repo, an architecture trade-off, a bug that is intermittent or not reproduced after two tries | `opus` |

Every `Agent` call names `model`: an omitted `model` inherits the main session's model. `fable` never does Dev, Tester
or DevOps work (code, review, test, deploy): those briefs run on `sonnet` or `opus` only. Tester briefs: `sonnet`;
DevOps briefs: the `medium` row. BA brief: `opus`; only the BA brief of a size L run may use `fable`. The PM plans in
the main session, on the model the user runs.

A pane executor maps the tier to a model in its own `providers.md` (`pm-orca`, claude: this table).

## Brief (≤30 lines)

Pointers, not copies: name the SRS rows and design sections, paste only the plan task row. Every brief is fresh and
self-contained; never "as discussed above". `pm-orca` adds its pane fields to these keys, never renames them.

```text
Role: <ba | dev | tester | devops> · Skill: <role skill to load, e.g. dev-implement>
Role boundary: <the role's "Does not" cell>
Goal: <one sentence, the user's intent>
Work: <the plan task row verbatim | the bug batch rows | the feature to test>
Sources: SRS .howl/ba/srs/<slug>.md §<n> · design .howl/ba/design/<slug>.md §<n> + its Test seams
May edit: <files, directories> · Must not edit: <...>
Repo constraints: <copy the SKILL.md Repo constraints bullets>
Principles: follow the YAGNI ladder, KISS, DRY; no new dependency for one call site
Verify: <the task's Verify command, then the exact lint / typecheck / test / coverage commands>
Batch: <bug-NN / fix-NN paths, when any>
Return ≤30 lines: `### Return — <task n | batch NN>` with bullets files · commands + exit codes · output paths ·
open questions (each with a recommended answer)
Stop only for: destructive op · security-sensitive change · side effect outside repo · every path is a guess
```

## Stop reasons (the only four)

1. Destructive or irreversible operation (delete data, rewrite history, drop a column).
2. Security-sensitive change (authorization, CORS/CSP, secrets, auth filters).
3. Side effect outside the repo: package, migrate, deploy, commit, push, an external API call with side effects.
4. Every path is a guess: no evidence in the repo, the SRS, the design or the codebase map to pick one.

Everything else is a `Ruling:` in the ledger ([format.md](format.md#rulings)), then continue.

Not a stop: the out-of-tree coverage measurement of `dev-implement` (`references/coverage.md` §1b).

## Fix-loop breaker

The implementer ↔ reviewer loop for `patch` findings: ≤5 rounds per task.

- Implementer → reviewer → implementer is one round.
- Round ≥4: discard the implementer's context; brief a fresh implementer one tier up (already `hard`: same tier)
  with the reviewer's findings verbatim.
- Round 5 still red → stop, present the diff, findings and rulings, ask.
- The spec loopback cap (≤2, [flow.md](flow.md) step 3) is counted separately and resets this counter.

## Invariants

- A reviewer never edits; it returns findings in `dev-review` format.
- Explore agents return distilled `file:line` lines with one line of meaning each; the main session reads the cited
  lines, not whole files.

## Pane executors

`pm-orca` (howls-orca) or `pm-herdr` (howls-herdr, deprecated: bug fixes only), chosen at [flow.md](flow.md) step 0.7.
Every step handed to Dev, Tester or DevOps runs in a pane instead of a subagent (steps 3–4, docs and report). `pm-orca`
runs workers on agy / codex panes or headless muse; when all three are out of quota it hands the same brief to a claude subagent on this
file's tier model, records the switch under its `## Decisions` and tells the user in one line (its defined channel, not
the silent fallback rule 12 forbids). BA: under `pm-orca` the root pane holds the BA role too and writes the SRS, the
design and the `DESIGN.md` additions itself with the BA skills loaded (no pane, no brief); `pm-herdr` keeps its BA
pane. Gate 1 confirms the choice in the plan's `## Team` block and the ledger `team:` line records it. Load the
executor skill and follow its "pm-orchestrate contract" section — the only definition of its inputs, ledger writes and
the `### Return — <orca | herdr> <slug>` block — then continue at step 5 (Gate 2). A ledger `next:` starting with
`orca:` / `herdr:` resumes through that skill. Its direct-dev entry may hand a task back here (no SRS and a `hard`
task) to run the full flow. `pm-herdr` is frozen: it keeps its own brief keys, and a `should` it reports counts as
`block`.
