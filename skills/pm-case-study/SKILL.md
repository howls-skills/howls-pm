---
name: pm-case-study
description: 'PM role, experience base for a project: recalls past lessons before a run, records one observed mistake
  ("record this lesson", "ghi lại bài học"), runs the end-of-run retro ("what did we learn", "retro", "rút kinh
  nghiệm") and promotes a proven case to the project known pitfalls (`AGENTS.md` `howl:context` block). Cases
  are short classified rules under `.howl/pm/study/` (Trigger, Root cause, Fix, Sweep, Rule, Evidence), never
  narratives. Commands: `recall` · `search` · `record` · `retro <slug>` · `promote <id>`. Not for: writing an SRS
  (ba-srs), code (dev-implement) or tests (tester-testcase); reviewing a diff (dev-review); mapping the codebase
  (dev-codemap); turning cases into project skills (pm-evolve); installing the context block (pm-init); anything
  derivable by reading the repo.'
argument-hint: "recall | search | record | retro <slug> | promote <id>"
---
# pm-case-study

Project overrides: when `.claude/skills/pm-case-study-x-*/SKILL.md` exists in the project, read it first; its rules
win over this file.

Experience base. Every case is a rule that changes how Claude must behave in this repo or on this stack, with a
source ref — not a narrative of how something was solved once. `pm-orchestrate` runs `recall` at run start and
`retro` at run end; everything else is on demand. Works standalone when `pm-orchestrate` is not used.

## When to use
- Run start: `recall <intent|area|paths>`; before touching an area listed in `.howl/pm/study/index.md`.
- Run end when a trigger fired (rule 1): `retro <slug>`.
- A mistake was just observed and corrected: `record`.
- Not for: review findings (`dev-review`), the project map (`dev-codemap`), or anything readable from the repo.

## Input / Output
Layout: `.howl/pm/study/index.md` (catalog) · `.howl/pm/study/cases/<id>.md`. Case ids are `<area>-<slug>`.

| Command | Input | Output |
| --- | --- | --- |
| `recall <intent\|area\|paths>` | Intent text, area or file paths | ≤5 cases, or `recall: none` |
| `search <query>` | Free text | ≤10 cases matched over the index and case bodies |
| `record` | One mistake observed now: what broke, real cause, fix, source ref | One case file (new or updated) + index row |
| `retro <slug>` | Run ledger, review findings, diff, test log, user corrections | ≤5 cases + index rows |
| `promote <id>` | A case with `confidence: 0.7` | One pitfall line in the project `AGENTS.md` block; `status: promoted` |

- **`retro`**: the ledger is `.howl/pm/runs/<slug>.md` or `.howl/pm/runs/done/<slug>.md`; the diff is
  `git diff <baseline_commit>..HEAD`. Without a ledger (standalone use), the sources are the conversation and the
  diff. The last line is `study: <ids | nothing to record>`, copied by `pm-orchestrate`.
- **`promote`**: adds `- <Rule line> (case <id>)` under `## Known pitfalls` inside the `<!-- howl:context -->` block
  of the project `AGENTS.md` (replacing the `- none yet` line); shows the diff before writing; never rewrites other
  lines. No block → fallback: the same line under a `## Pitfalls` heading of the project `CLAUDE.md` (create the
  heading when missing), and suggest `pm-init context`.

```md
### Recall — <intent>

- <id> · <confidence>
  - <rule, one imperative line>
```

## References to load
| Situation | File |
| --- | --- |
| Writing, updating or matching any case: format, taxonomy, confidence, gates, dedupe, index row, recall order | [references/case-rules.md](references/case-rules.md) |
| `retro`: triggers, sources, follow-through, decision, write-up | [references/retro.md](references/retro.md) |
| Blank case / catalog | [templates/case.template.md](templates/case.template.md) · [templates/index.template.md](templates/index.template.md) |

## Rules
1. Retro trigger: run it at run end when any of these happened.
   - A `block` finding, a test failing after GREEN (rework), an `intent_gap` / `bad_spec` loopback.
   - A ruling in the ledger, a runtime error in verify, a user correction.
   - L runs always retro.
2. Significance gate: record only if ≥1 holds.
   - Caused a `block` / `should` finding or rework; a user correction.
   - A misleading error whose real cause differs; a non-obvious working command.
   - A rule that changed how Claude must behave here; the same trigger seen a second time.
   - Ignore: typos, one-off outages, anything derivable from the repo, unverified guesses.
3. Quality gate before any write: a source ref that exists; the Rule is one imperative line naming the alternative.
   - ≤25 lines; no secrets, credentials, hostnames, internal URLs or personal data.
4. One case per root cause: same trigger and same fix already on file → update that case, never a new file.
   - Full decision tree in [references/case-rules.md](references/case-rules.md).
5. Confidence is earned: a new case is `0.3`; verified by a later run or seen again → `0.7`.
6. No time estimates, praise, blame or story; the Trigger is written for matching, the Rule says what to do instead.
7. `retro` writes ≤5 cases; nothing passes the gates → print `study: nothing to record` and write nothing.
8. Never delete a case: wrong or stale → `status: deprecated`; the replacing case names it in `supersedes`.
9. `recall` returns ≤5 cases, strongest match first; an area-only match is not a hit.
   - When the claude-mem `mem-search` skill is installed, also search it; otherwise skip silently.
10. `promote` requires `confidence: 0.7`; it edits only `## Known pitfalls` of the `AGENTS.md` `howl:context` block
    (fallback without a block: the project's `CLAUDE.md` `## Pitfalls`), nothing else.
11. Case bodies and the index are written in the language of the conversation; frontmatter keys and values English.

## Done report (< 30 lines)

`### Done — study`

- Command · sources read (ledger, findings, diff range, test log, n previous cases).
- Cases, one sub-bullet each: `id · type · area · confidence · new | updated (recurrence n) | deprecated`.
- Follow-through on recalled cases: applied / ignored (ids).
- Promote candidates (ids), or none.
- Evolve candidates (clusters or recurring cases per `pm-evolve` rule 1) → suggest `pm-evolve scan`, or none.

`study: <ids | nothing to record>` — always one line, last.
