# Format

Reply in the language the user writes in and write `.howl/pm/` documents in the same language. Single owner of
the shape of what howls-pm prints to the console and writes under `.howl/pm/`. Two registers, never mixed: a
**console block** is read once in the session and stays terse; a **document** is read later by someone who was
not in the session and is written as prose.

## Console blocks
- Keys, ids, paths, commands and quoted error text stay verbatim, in backticks (documents too).
- Open with `### <Block> — <slug>` (`### Done — invoice-approval`); a block of ≤3 bullets may open with a bold line.
- One idea per bullet, ≤ ~100 characters; detail goes to a sub-bullet, never to the same line.
- Lists of files, tests, commands, findings: one sub-bullet each.
- Shorter than 30 lines; more → cut detail into a file the block names.
- Never "should work" / "probably": every claim carries its command and exit code.

Blocks in use: `Recall`, `Resume`, `Gate 1`, `Handoff`, `Return`, `Done`.

### Gate 1
`### Gate 1 — <slug>`, bullets in this order: **Run** (size · flow · executor) · **Documents** (each draft path with
its counts: acceptance rows, test seams, ADRs, tasks and waves; the run report path) · **Tasks** (only `layer-only` rows, each with its
reason; none → omit) · **Team** (tester with the SRS section behind a level above `happy` · devops · executor) ·
**Questions** (one numbered list, each with `Recommended:`; decisions answered at step 0.5 are not asked again).

## Run report
`.howl/pm/reports/<slug>.html`, one per run, for a reader who was not in the session (often not technical). Create it
with `node <lib>/html-doc.mjs new <SKILL_DIR>/templates/report.template.html .howl/pm/reports/<slug>.html SLUG=<slug>
--lang <DOC_LANG> --apply` (`<lib>` = `../howls-lib/scripts` from the skill directory), then edit it in place; page,
figure and screenshot rules: `../howls-lib/references/html-doc.md`. Sections and who fills them: flow.md step 2
(Gate 1) and step 5 (Gate 2). Screenshots go in `.howl/pm/reports/<slug>.assets/`. The Gate 1 block, the Gate 2
question and the Done block name the file and never copy its content.

## Lines that stay one line (grep targets)
- Ledger header keys: `step:`, `task:`, `next:`, `updated:`, `started:`, `finished:`, `changelog:`.
- Evidence lines: `TEST-FIRST: …`, `RED: <cmd> exit <n> · <n> failed`, `GREEN: <cmd> exit 0 · <n> passed`.
- `study: <ids | nothing to record>`, `recall: none`, the count line `block N · nit N`.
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
