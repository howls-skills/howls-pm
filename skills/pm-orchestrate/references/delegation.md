# Delegation

Load when a run has ≥2 disjoint tasks, needs reviewers, fans out Explore agents or uses a pane executor. Single owner of tiers, worker briefs and stop reasons across every executor. The main session owns Plan mode, the ledger and every ruling; workers never enter Plan mode. Every worker holds one role (SKILL.md `## Roles`), reads that role's skill from its `file:` path, and works from the brief alone. Mark a delegated task `doing (<owner>)` before sending the brief and `done` only after independent verification (rule 4).

## When and to whom

- Fan out independent work along the Frontier DAG: read-only exploration, disjoint-file tasks, parallel 2-axis reviewers. ≤5 subagents at once under executor `subagents`; under `pm-orca`, total active workers (panes and subagents combined) follow `pm-orca`'s `MAX_PARALLEL`.
- Never assign two writers to the same file or coupled migrations in parallel.
- Don't delegate what one tool call answers. A brief exceeding 30 lines signals two tasks.
- Reviewers ≠ implementer, at ≥ the implementer's tier (`opus` for integration 2-axis review).

| Tier / Role | Work | Subagent model (Claude) |
| --- | --- | --- |
| `easy` | Small and mechanical: locate, rename, typo, grep report | `sonnet` |
| `medium` | Standard vertical-slice task with tests, routine bug fix, refactor inside existing repo patterns | `sonnet` |
| `hard` | Cross-module, data model, public API, security, concurrency, novel algorithm, architecture trade-off, intermittent bug | `opus` |
| `ba` | SRS, design, ADRs, `DESIGN.md` (`pm-orca` runs `ba` on `agy` `auto-neon` pane; Claude fallback uses this row) | `opus` |
| `tester` | Blackbox test cases, test runs, bug batches, report | `sonnet` |
| verify & merge (step 3.3) / `explore` | Shared exploration notes (`context.md`), targeted post-task verify + `--no-ff` merge | `sonnet` |

Always pass `model` explicitly on every `Agent` call (an omitted `model` inherits the main session's model). `fable` never executes Dev, Tester, DevOps, Explore or verify & merge (step 3.3) briefs.

A pane executor maps each tier/role to its own provider models (`pm-orca` → `references/providers.md`, where `ba` defaults to `[auto-neon, auto-carbon]` on `agy`; Claude fallback uses this table).

## Brief (≤30 lines)

Pointers, not copies: reference `context.md`, SRS rows and design sections; paste only the plan task row. Always include `file:` with the resolved `SKILL.md` path(s) on disk so user-invoked skills (`disable-model-invocation: true`) load cleanly via `Read`.

```text
Role: <ba | dev | tester | devops> · Skill: <skill(s)> · file: <absolute SKILL.md path(s)>
Role boundary: <the role's "Does not" cell>
Goal: <one sentence, the user's intent>
Context: <path to shared context.md> (omit for tester)
Work: <the plan task row verbatim | BA scope + Step 0.5 answers | review range + axis | bug batch rows | feature to test>
Sources: SRS .howl/ba/srs/<slug>.html §<n> · design .howl/ba/design/<slug>.html §<n> (when present) + Test seams
May edit: <files, directories> · Must not edit: <...>
Repo constraints: <copy SKILL.md Repo constraints bullets>
Principles: YAGNI ladder, KISS, DRY; no new dependency for one call site
Verify: <fast targeted Verify command for this slice>
Batch: <bug-NN / fix-NN paths, when any>
Return ≤30 lines: `### Return — <task n | batch NN>` with bullets skills · files · commands + exit codes · output paths · unasked decisions · open questions (each with Recommended:)
Stop only for: destructive op · security-sensitive change · side effect outside repo · every path is a guess
```

## Stop reasons (the only four)

1. Destructive or irreversible operation (delete data, rewrite history, drop a column).
2. Security-sensitive change (authorization, CORS/CSP, secrets, auth filters outside approved spec).
3. Side effect outside the repo: package, migrate, deploy, commit (except worktree commits explicitly authorised by `pm-orca`), push, external API calls with side effects.
4. Every path is a guess: no evidence in the repo, SRS, design or codebase map to pick one.

Everything else is a `Ruling:` in the ledger ([format.md](format.md#rulings)), then continue. Out-of-tree coverage measurement (`dev-implement` `references/coverage.md` §1b) is not a stop reason.

## Fix-loop breaker

The implementer ↔ reviewer loop for `patch` findings: ≤5 rounds per run (≤3 rounds under `pm-orca`).

- Implementer → reviewer → implementer is one round.
- Round ≥4 (round 3 under `pm-orca`): discard implementer context; brief a fresh implementer one tier up (already `hard`: same tier) with findings verbatim.
- Final round still red → stop, present diff, findings and rulings, ask.
- The spec loopback cap (≤2, [flow.md](flow.md) step 3) is counted separately and resets this counter.

## Invariants

- Reviewers never edit; they return findings in `dev-review` format (≤400 words per axis).
- Explore agents save shared notes to `context.md` (≤120 lines of verified `file:line` pointers and conventions) so PM, BA and all implementers reuse one survey.
- Verify & merge (step 3.3) runs one at a time against `<ROOT>`, checks targeted tests and scope, merges `--no-ff`, and returns ≤12 lines so verbose build/test logs stay out of the PM's context.

## Pane executors

`pm-orca` (howls-orca) or `pm-herdr` (howls-herdr, deprecated: bug fixes only), chosen at [flow.md](flow.md) step 0.7. Every role step (BA, Dev, Tester, DevOps, docs, report) runs through the executor:
- **`pm-orca`**: runs `ba` on an `agy` Neon pane (`models.agy.ba = [auto-neon, auto-carbon]`) before Gate 1 (via `init.sh --slug <slug>`, no branch switch) and closes it right after Gate 1; runs Dev, Tester and DevOps on agy / codex panes or headless muse (Claude subagents per this table when all three are out of quota); verifies and merges with its own `scripts/merge.sh` (step 3.3); keeps only `## Panes` in `board.md` (single state source in the ledger).
- **`pm-herdr`** (frozen): keeps its own BA/Dev/Tester/DevOps panes and brief keys; a `should` it reports counts as `block`.

Gate 1 confirms the executor in `## Team` and the ledger `team:` line records it. Load the executor skill and follow its "Called by pm-orchestrate" section, then continue at step 5 (Gate 2). A ledger `next:` starting with `orca:` / `herdr:` resumes through that skill.
