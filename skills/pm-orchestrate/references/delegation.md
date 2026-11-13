# Delegation

Load when a run has ≥2 disjoint tasks, needs a reviewer, or fans out Explore agents. The main session owns Plan
mode, the ledger and every ruling; subagents never call `EnterPlanMode`. Every subagent is briefed as exactly one
role (SKILL.md `## Roles`) and loads that role's skill. A delegated task is marked
`doing (agent-<n> (<model>))` before the brief goes out and `done` only after its return is verified.

## When and to whom

- Fan out only independent work: read-only exploration, disjoint-file tasks, parallel reviewers. ≤5 agents at once.
- Never two writers on one file; never fan out coupled tasks (shared contract, shared file, ordered migrations).
- Don't delegate what one tool call answers, or what needs more than a 30-line brief (too coupled).
- Reviewer ≠ implementer, at ≥ the implementer's capability.

| Work | Model |
| --- | --- |
| Locate, rename, typo, grep report, Explore scopes | `sonnet` |
| Implement one plan task with its tests, bug fix, multi-file refactor | `opus` |
| Architecture trade-off, hard debugging (intermittent, or not reproduced after two tries) | `fable` |
| Review | ≥ implementer's model |

## Brief template (≤30 lines)

```text
Role: <ba | dev | tester | devops> · Skill: <role skill to load, e.g. dev-implement>
Goal: <one sentence, the user's intent>
SRS: .howl/ba/srs/<slug>.md §<n> · Design: .howl/ba/design/<slug>.md · Plan task: <copied verbatim>
Files you own: <list> · Files you must not touch: <list>
Repo constraints: <copy the SKILL.md Repo constraints bullets> · Role boundary: <the role's "Does not" cell>
Principles: follow the YAGNI ladder, KISS, DRY; no new dependency for one call site
Commands: <exact lint / test / coverage commands> · Batch in/out: <bug-NN / fix-NN paths, when any>
Return ≤30 lines: `### Return — <task n | batch NN>` with bullets files · commands + exit codes · output paths ·
open questions
Stop only for: destructive op · security-sensitive change · side effect outside repo · every path is a guess
```

Every brief is fresh and self-contained; never "as discussed above".

## Stop reasons (the only four)

1. Destructive or irreversible operation (delete data, rewrite history, drop a column).
2. Security-sensitive change (authorization, CORS/CSP, secrets, auth filters).
3. Side effect outside the repo: package, migrate, deploy, commit, push, an external API call with side effects.
4. Every path is a guess: no evidence in the repo, the SRS, the design or the codebase map to pick one.

Everything else is a `Ruling:` in the ledger ([format.md](format.md#rulings)), then continue.

## Fix-loop breaker

The implementer ↔ reviewer loop for `patch` findings: ≤5 rounds per task.

- Implementer → reviewer → implementer is one round.
- Round ≥4: discard the implementer's context; brief a fresh implementer on the next stronger model with the
  reviewer's findings verbatim.
- Round 5 still red → stop, present the diff, findings and rulings, ask.
- The spec loopback cap (≤2, [flow.md](flow.md) step 3) is counted separately and resets this counter.

## Invariants

- A reviewer never edits; it returns findings in `dev-review` format.
- Explore agents return distilled `file:line` lines with one line of meaning each; the main session reads the cited
  lines, not whole files.
- A subagent's "done" is a claim: verify with `git diff` or command output before writing the ledger line.

## Herdr

Deprecated: bug fixes only, prefer `pm-orca`.

The executor is the user's answer to the question of [flow.md](flow.md) step 0.7, asked on every run right after
sizing, before step 1; there is no default. With `pm-herdr`, every step handed to a role runs in a herdr
pane instead of a subagent: BA from step 1, Dev/Tester/DevOps in steps 3–4, docs and report; one pane per role
instance, closed when that role's assignment is done. Gate 1 confirms the choice in the plan's `## Team` block (no
second gate) and the ledger `team:` line records it. Load `pm-herdr` and follow its "pm-orchestrate contract" section
— the only definition of inputs, ledger writes and the `### Return — herdr <slug>` block; then continue at step 5
(Gate 2). A ledger `next:` starting with `herdr:` resumes through `pm-herdr`. `pm-herdr`'s direct-dev entry may hand a
task back here (no SRS and a `hard` task) to run the full flow.

## Orca

`executor: pm-orca` (howls-orca) is the third answer to the step 0.7 question ([flow.md](flow.md)).
It is the same channel contract as herdr with Orca terminals instead of herdr panes: load `pm-orca`
and follow its "pm-orchestrate contract" section (inputs, ledger writes, the `### Return — orca <slug>` block), then
continue at step 5 (Gate 2). A ledger `next:` starting with `orca:` resumes through `pm-orca`. `pm-orca`'s direct-dev entry may hand a
task back here (no SRS and a `hard` task) to run the full flow, like `pm-herdr`'s.
