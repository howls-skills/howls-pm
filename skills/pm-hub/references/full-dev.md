# Full dev (L)

Load for size L: new module or service, state/approval flow, schema, cross-module work, or the user asked for
"design". Same skeleton as [quick-dev.md](quick-dev.md); the differences are a longer Plan mode (spec + architecture
+ plan), phased build order and a mandatory retro.

## Step 0 · Recall

Identical to quick-dev step 0. A new repo without code → no `project.md` yet; skip `dev-learn`, note it in the ledger.

## Step 1 · Clarify

As quick-dev step 1, plus: confirm the feature name `<slug>` (kebab-case), whether there is a UI or only an API, and
whether the work extends an existing module or creates one.

## Step 2 · Plan (gate)

Everything happens inside `EnterPlanMode`; the plan file holds these blocks in order:

0. **Bug first** — an L-sized defect still starts with `dev-debug`, exactly as quick-dev step 2; the diagnosis
   precedes the spec and the reproduction is task 1.
1. **Spec** — dispatch `ba-spec`; it writes the spec into the plan file. Status values come from its vocabulary.
2. **Architecture** — dispatch `dev-architecture`: module layout, contracts between modules, ADR drafts. A deviation
   from the repo's existing layout needs an ADR, not a comment.
3. **Plan** — [../templates/plan.template.md](../templates/plan.template.md): tasks grouped by layer in dependency
   order (storage → domain → API → UI), each with its failing test, files and the acceptance row it satisfies; mark
   disjoint tasks eligible for delegation. No placeholders.
4. **Exploration** — 2–4 `sonnet` Explore agents with fixed scopes (build & modules, server side, client side, docs
   & ADRs), each ≤40 lines of `file:line`, kept in the plan's `## Code map` with `explored_at: <sha>`.
   - More than ~8 tasks → `## Parts`; part 1 is the most important self-contained slice.
5. `ExitPlanMode` = gate. Questions that block a whole path are asked here; questions that affect one task become
   `Ruling:` lines after approval.
6. After approval the spec's entity, field, state, transition, role and audit sections are human-owned; changing one
   needs a new approval, not a Change log row.

After approval, before any code:

- spec → `.howl/ba/specs/<slug>.md` (status `approved`, `baseline_commit`), ADRs → `.howl/dev/adr/` (via
  `dev-architecture`), plan → `.howl/pm/plans/<slug>.md`, ledger → `.howl/pm/runs/<slug>.md`;
  later parts → `.howl/pm/deferred.md`.
- `ba-test-cases <spec>` → `.howl/ba/test-cases/<slug>.md`, no approval question (hub rule 9).

## Step 3 · Build

Per task: `dev-tdd` (test first) → subagent implementation → ledger line per [run-state.md](run-state.md).

- Order is fixed by the plan's layers; a layer starts only when the contract it consumes is written (or a stub was
  agreed in the plan).
- Tasks coupled through one contract run in order; disjoint tasks fan out ([delegation.md](delegation.md)).
- Shared files (manifests, global config, shared translation files, design tokens) have one writer: the main session.
- A later layer that finds an earlier decision wrong stops and goes back to that phase (hub rule 7): spec change →
  Change log row + re-approval of the section; ADR change → a new ADR that supersedes the old one.

## Step 4 · Review

Quick-dev step 4 applies in full. Additionally for L:

- Review each layer's output as soon as it is written, not only at the end, so a `block` in the domain layer is not
  found after the UI is built.
- Every transition, role × capability row and `TC-n` row needs a test that ran or a `pending` line with reason.
- `intent_gap` re-enters Plan mode with the whole spec visible.

## Step 5 · Verify

1. `dev-verify` end-of-run pass once: lint, typecheck, build, all test suites.
2. Changes to storage, migrations or packaging: evidence must come from the real engine or tool the project uses;
   an in-memory substitute is not evidence for a migration.
3. `dev-docs` changelog (an L run always has a user-visible change).
4. `### Done` block listing the owner-run steps explicitly (migrate, deploy, configure).

## Step 6 · Study & archive

- L always retros: `pm-study retro <slug>`.
- Spec and test cases `done`, ADRs `Accepted` (split: only the plan's `## Parts` row until the last part).
- Archive the ledger per [run-state.md](run-state.md#archive); confirmed cases → `pm-study promote` candidates in the
  done report.
