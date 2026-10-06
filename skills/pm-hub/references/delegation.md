# Delegation

Load when a run has ≥2 disjoint tasks, needs a reviewer, or fans out Explore agents. The main session owns Plan
mode, the ledger and every ruling; subagents never call `EnterPlanMode`. A delegated task is marked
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
Goal: <one sentence, the user's intent>
Spec: .howl/ba/specs/<slug>.md §<n> · Plan task: <copied verbatim, incl. its test>
Files you own: <list> · Files you must not touch: <list>
Repo constraints: <copy the hub's Repo constraints bullets>
Principles: follow the YAGNI ladder, KISS, DRY; no new dependency for one call site
Test gate: write the failing test first (dev-tdd); test command: <exact command>
Return ≤30 lines: `### Return — task <n>` with bullets files · commands + exit codes · tests written first ·
open questions
Stop only for: destructive op · security-sensitive change · side effect outside repo · every path is a guess
```

Every brief is fresh and self-contained; never "as discussed above".

## Stop reasons (the only four)

1. Destructive or irreversible operation (delete data, rewrite history, drop a column).
2. Security-sensitive change (authorization, CORS/CSP, secrets, auth filters).
3. Side effect outside the repo: package, migrate, deploy, commit, push, an external API call with side effects.
4. Every path is a guess: no evidence in the repo, the spec or `project.md` to pick one.

Everything else is a `Ruling:` in the ledger ([format.md](format.md#rulings)), then continue.

## Fix-loop breaker

The implementer ↔ reviewer loop for `patch` findings: ≤5 rounds per task.

- Implementer → reviewer → implementer is one round.
- Round ≥4: discard the implementer's context; brief a fresh implementer on the next stronger model with the
  reviewer's findings verbatim.
- Round 5 still red → stop, present the diff, findings and rulings, ask.
- The spec loopback cap (≤2, [quick-dev.md](quick-dev.md) step 4) is counted separately and resets this counter.

## Invariants

- A reviewer never edits; it returns findings in `dev-verify` format.
- Explore agents return distilled `file:line` lines with one line of meaning each; the main session reads the cited
  lines, not whole files.
- A subagent's "done" is a claim: verify with `git diff` or command output before writing the ledger line.

## Herdr

When `howls-herdr` is installed and `HERDR_ENV=1`, the build (steps 3–5) of an M/L run may go to a herdr team
instead of subagents (hub rule 14). howls-herdr owns roles, panes, worker plan approval and the diff audit; the hub
keeps the ledger and every rule of this file still applies to what comes back.
