# Retro

Load for `retro <slug>`. Four steps: gather → analyze → decide → write. The retro decides what changes future
behaviour; it is not a summary of the run. Case format, gates and dedupe: [case-rules.md](case-rules.md).

## Triggers

Run when at least one trigger below is true, and always for an L run; otherwise print `study: nothing to record`
and stop.

| Trigger | Where to look |
| --- | --- |
| `block` finding | ledger `## Evidence` review lines; `dev-review` output |
| Test failing after GREEN | task lines with a second RED, the test log |
| `intent_gap` / `bad_spec` loopback | ledger review classes; SRS change log |
| Ruling | ledger `## Rulings` |
| Runtime error in verify | verify output, stack traces |
| User correction | the conversation: "no, …", "that is wrong", "use X instead", a reverted edit |

## 1. Gather

Read in this order; a missing source narrows the retro, never blocks it:

1. The ledger: step reached, task lines, rulings, evidence, the `recall:` ids (the follow-through set).
2. Review findings: every finding with its severity and class.
3. Diff: `git diff <baseline_commit>..HEAD --stat`, then only the files the findings and rework point at.
4. Tests: RED → GREEN lines, tests that went red again, `pending` lines and why.
5. User corrections, quoted verbatim into working notes.
6. Previous cases: `search` the touched areas and paths.

## 2. Analyze

For each candidate lesson:

- **Cite the source** — ledger line, finding, commit, test name or quoted correction. No source → drop it.
- **Root cause, not symptom** — ask once "why did the run believe the wrong thing?"; that is the Root cause.
- **Behaviour test** — does it change how Claude should behave next time here? No → drop it.
- **Classify** — type / area / stack / scope / tags; `scope: stack` only when the trigger has nothing to do with this
  repo's own code.
- **Check or case** — a violation a machine can detect (grep, lint rule, type check, test) becomes a check, not a
  case: propose the command for `.howl/config.yaml` `commands:` or for CI through `devops-pipeline`, listed in the
  done report as a next step for the PM. Only a judgement call becomes a case.
- **Dedupe** — run the decision tree against the cases found in step 1.6.

Follow-through: apply the recalled-case moves of [case-rules.md](case-rules.md#confidence) to every `recall:` id.

Subagent findings are claims: re-open the file, commit or test before a case cites them.

## 3. Decide

Apply the significance gate, then the quality gate to each draft. Keep at most 5, preferring a `block`, a user
correction or a recurrence; append the rest as one line each to the ledger's `## Evidence`. Zero survivors →
`study: nothing to record`, but still apply the follow-through updates. A ruling becomes a `decision` case only when
the same choice will face the next run.

## 4. Write

1. Case files, new or updated per the dedupe tree; `first_seen` / `last_seen` today for new cases.
2. Index rows: append new, rewrite updated, mark deprecated. Parity: every `cases/*.md` has exactly one row.
3. Any case now at `confidence: 0.7` → "promote candidate" in the done report.
4. Done report per SKILL.md, ending with `study: <id, id | nothing to record>`.

Never write time estimates, praise or blame; never quote a person by name; never paste secrets or hostnames.
