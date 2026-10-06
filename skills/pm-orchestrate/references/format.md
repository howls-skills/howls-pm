# Format

Single owner of the shape of what howls-pm prints to the console and writes under `.howl/pm/`. Two registers,
never mixed: a **console block** is read once in the session and stays terse; a **document** is read later by
someone who was not in the session and is written as prose.

## Language
- Reply in the language the user writes in; write documents in the same language unless the user asks otherwise.
- Keys, ids, paths, commands and quoted error text stay verbatim, in backticks.

## Console blocks
- Open with `### <Block> — <slug>` (`### Done — invoice-approval`); a block of ≤3 bullets may open with a bold line.
- One idea per bullet, ≤ ~100 characters; detail goes to a sub-bullet, never to the same line.
- Lists of files, tests, commands, findings: one sub-bullet each.
- Shorter than 30 lines; more → cut detail into a file the block names.
- Never "should work" / "probably": every claim carries its command and exit code.

Blocks in use: `Recall`, `Resume`, `Handoff`, `Return`, `Done`.

## Lines that stay one line (grep targets)
- Ledger header keys: `step:`, `task:`, `next:`, `updated:`, `started:`, `finished:`, `changelog:`.
- Evidence lines: `TEST-FIRST: …`, `RED: <cmd> exit <n> · <n> failed`, `GREEN: <cmd> exit 0 · <n> passed`.
- `study: <ids | nothing to record>`, `recall: none`, the count line `block N · should N · nit N`.
- One row per entry in `.howl/pm/study/index.md` and `.howl/pm/runs/done/INDEX.md`.
- A ledger task line: `- task <n> · <state> · <SRS rows | no logic>`; evidence and files are sub-bullets.
- A ledger batch line: `- bug-NN → <dev owner> · fix-NN → tester · <open n · verified n · reopened n>`.
- A table only when it has ≤5 columns and every cell is ≤ ~60 characters.

## Documents are prose
- Narrative sections (plan Goal, ledger Rulings and Handoff `watch out`,
  deferred `summary`, study case lines) are complete sentences for a reader outside the session.
- No telegraphic fragments chained with `—`, `·` or `;`; no invented abbreviations.
- A compressed reply style (caveman, "be brief") governs console output only, never a file, a commit message or a
  subagent brief.

## Rulings
A ruling is a lead line plus two sub-bullets; the lead line stays greppable:

```text
- Ruling: <what was decided, one sentence>
  - why: <one or two sentences>
  - cost if wrong: <one sentence>
```
