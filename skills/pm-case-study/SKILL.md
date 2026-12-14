---
name: pm-case-study
description: 'PM role: recalls past lessons before a run, records observed mistakes ("ghi lại bài học"), runs end-of-run retro ("rút kinh nghiệm"), and promotes proven cases to AGENTS.md. Not for: project skills (pm-evolve).'
argument-hint: "recall | search | record | retro <slug> | promote <id> | lint"
---
# pm-case-study

Project overrides: when `.claude/skills/pm-case-study-x-*/SKILL.md` exists in the project, read it first; its rules
win over this file.

Experience base. Every case is a rule that changes how Claude must behave in this repo or on this stack, with a
source ref — not a narrative of how something was solved once. `pm-orchestrate` runs `recall` at run start and
`retro` at run end; everything else is on demand. Works standalone when `pm-orchestrate` is not used.

## Input / Output
Layout: `.howl/pm/study/index.md` (catalog) · `.howl/pm/study/cases/<id>.md`. Case ids are `<area>-<slug>`.

| Command | Input | Output |
| --- | --- | --- |
| `recall <intent\|area\|paths>` | Intent text, area or file paths; also before touching an indexed area | Matching cases (rule 9), or `recall: none` |
| `search <query>` | Free text | ≤10 cases matched over the index and case bodies |
| `record` | One mistake observed now: what broke, real cause, fix, source ref | One case file (new or updated) + index row |
| `retro <slug>` | Run ledger, review findings, diff, test log, user corrections | ≤5 cases + index rows |
| `promote <id>` | A case with `confidence: 0.7` | One pitfall line in the project `AGENTS.md` block; `status: promoted` |
| `lint` | `.howl/pm/study/` | Format, quality-gate and index-parity errors per case, or 0 errors |

Script: `python3 <SKILL_DIR>/scripts/study.py recall|search|lint|promote` ([scripts/study.py](scripts/study.py);
`promote` needs `node` and the `howls-lib` skill). It owns the deterministic part — matching, ranking, format and
parity checks, the pitfall splice; `record` and `retro` stay judgement and use `search` + `lint` around each write.

- **`recall`**: `study.py recall "<intent>" [--paths <p>...] [--diff]` prints the `### Recall — <intent>` block
  (`- <id> · <confidence>` + rule) or `recall: none`; then add claude-mem hits per
  [references/case-rules.md](references/case-rules.md#how-recall-matches) step 4.
- **`retro`**: the ledger is `.howl/pm/runs/<slug>.md` or `.howl/pm/runs/done/<slug>.md`; the diff is
  `git diff <baseline_commit>..HEAD`. Without a ledger (standalone use), the sources are the conversation and the
  diff. The last line is `study: <ids | nothing to record>`, copied by `pm-orchestrate`.
- **`promote`**: `study.py promote <id>` prints the diff (`- <Rule line> (case <id>)` under `## Known pitfalls` of
  the `AGENTS.md` `howl:context` block, replacing `- none yet`; no block → `## Pitfalls` of `CLAUDE.md` + suggest
  `pm-init context`) and the case's `status: promoted`; show it, then rerun with `--apply` after the user confirms.
  Refused (exit 1) below `confidence: 0.7`, for a deprecated case, or on unbalanced markers.

## References to load
| Situation | File |
| --- | --- |
| Writing, updating or matching any case: format, taxonomy, confidence, gates, dedupe, index row, recall order | [references/case-rules.md](references/case-rules.md) |
| `retro`: triggers, sources, follow-through, decision, write-up | [references/retro.md](references/retro.md) |
| Blank case / catalog | [templates/case.template.md](templates/case.template.md) · [templates/index.template.md](templates/index.template.md) |

## Rules
1. Retro trigger: run it at run end when a trigger of [references/retro.md](references/retro.md#triggers) fired.
2. Significance gate: record only if ≥1 holds.
   - Caused a `block` finding or rework; a user correction.
   - A misleading error whose real cause differs; a non-obvious working command.
   - A rule that changed how Claude must behave here; the same trigger seen a second time.
   - Ignore: typos, one-off outages, anything derivable from the repo, unverified guesses.
3. Quality gate before any write: a source ref that exists; the Rule is one imperative line naming the alternative.
   - ≤25 lines; no secrets, credentials, hostnames, internal URLs or personal data.
   - After writing cases or index rows, `study.py lint` must report 0 errors for them.
4. One case per root cause: same trigger and same fix already on file → update that case, never a new file.
   - Full decision tree in [references/case-rules.md](references/case-rules.md).
5. Confidence is earned, never set by hand: [references/case-rules.md](references/case-rules.md#confidence).
6. No time estimates, praise, blame or story; the Trigger is written for matching, the Rule says what to do instead.
7. `retro` writes ≤5 cases; nothing passes the gates → print `study: nothing to record` and write nothing.
8. Never delete a case: wrong or stale → `status: deprecated`; the replacing case names it in `supersedes`.
9. `recall` matches, ranks and caps per [references/case-rules.md](references/case-rules.md#how-recall-matches), through
   `study.py recall`; never pad its result with area-only guesses.
10. `promote` requires `confidence: 0.7`; it edits only the target named under Input / Output, nothing else.
11. Case bodies and the index are written in the language of the conversation; frontmatter keys and values English.

## Done report (< 30 lines)

`### Done — study`

- Command · sources read (ledger, findings, diff range, test log, n previous cases).
- Cases, one sub-bullet each: `id · type · area · confidence · new | updated (recurrence n) | deprecated`.
- Follow-through on recalled cases: applied / ignored (ids).
- Promote candidates (ids), or none.
- Checks proposed instead of cases ([references/retro.md](references/retro.md#2-analyze)), as next steps for the PM, or none.
- Evolve candidates (clusters or recurring cases per `pm-evolve` rule 1) → suggest `pm-evolve scan`, or none.

`study: <ids | nothing to record>` — always one line, last.
