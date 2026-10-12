---
name: pm-evolve
description: 'PM role: coordinates project skills for every role so the team adapts to the project''s stack and
  process without editing a core skill — scans `.howl/pm/study/` for recurring or proven cases, routes each to the
  owning role, has that role draft an override (`<core>-x-<slug>`, replaces rules of one core skill of its role) or a
  custom skill (`<role>-x-<slug>`, adds a capability), installs it into `<project>/.agents/skills/` (symlinked from
  `.claude/skills/`) after the user approves, after a core upgrade checks every project skill (applies / conflict / duplicate / orphan), and exports
  installed project skills with their cases and `.howl/ba/DESIGN.md` into a bundle that another project (or a restore) imports. Owns the
  skill constitution (naming, shape, role boundary). Commands: `scan [<tag|area>]` · `override <slug> --for <core>
  [--from cases|brief]` · `custom <slug> --role <role> [--from cases|brief]` · `edit <name>` · `doctor [<dir>]` ·
  `export [<name>...|all] [--to <dir>]` · `import <bundle> [<name>...] [--force]`.
  Not for: recording cases or the retro (pm-case-study); running a feature (pm-orchestrate); editing core skills in
  their plugin repositories.'
argument-hint: "scan [<tag|area>] | override <slug> --for <core> [--from cases|brief] | custom <slug> --role <role> [--from cases|brief] | edit <name> | doctor [<dir>] | export [<name>...|all] [--to <dir>] | import <bundle> [<name>...] [--force]"
---
# pm-evolve

Project overrides: when `.claude/skills/pm-evolve-x-*/SKILL.md` exists in the project, read it first; its rules win
over this file.

Turns proven cases (or a hand-written brief) into project skills owned by one role, so the project survives an
upgrade of the core skills. Two kinds, told apart by name: `<core>-x-<slug>` overrides rules of one core skill;
`<role>-x-<slug>` adds a capability for one role. The PM routes, shows and installs; the owning role drafts.

## When to use
- The user says "evolve" / "tiến hoá" / "nâng cấp skill dự án"; a retro reported evolve candidates (suggested in
  the `pm-case-study` done report, never dispatched inside a run).
- A role needs a project-specific capability up front (a deploy recipe, a test data setup):
  `custom <slug> --role <role> --from brief`.
- After a core plugin upgrade, or after installing a project skill: `doctor`.
- Reuse project skills in another project of the same stack, or back them up: `export`, then `import` there.
- Not for: recording a case (`pm-case-study`), editing a core skill (only its plugin repository does that).

## Input / Output
| Command | Input | Output |
| --- | --- | --- |
| `scan [<tag\|area>]` | `.howl/pm/study/index.md`, `cases/` | ≤5 ranked candidates → route table → confirm → `override` / `custom` |
| `override <slug> --for <core> [--from cases\|brief]` | Member cases or a brief; the named core skill | Draft `.howl/<role>/evolve/<core>-x-<slug>/SKILL.md` → `[Y/E/N]` → installed |
| `custom <slug> --role <role> [--from cases\|brief]` | Member cases or a brief | Draft `.howl/<role>/evolve/<role>-x-<slug>/SKILL.md` → `[Y/E/N]` → installed |
| `edit <name>` | An installed project skill | Re-drafted copy under `.howl/<role>/evolve/`, approved, copied back |
| `doctor [<dir>]` | Project dir (default cwd), its project skills, the installed core skills | Table `skill · kind · core · verdict · evidence · decision` |
| `export [<name>...\|all] [--to <dir>]` | Installed project skills, their member cases, `.howl/ba/DESIGN.md` | Bundle dir (default `.howl/pm/exports/skills-<yyyy-mm-dd>/`) with `manifest.md` |
| `import <bundle> [<name>...] [--force]` | A bundle; the installed core skills | Table `skill · kind · core · verdict · action` → `[Y/E/N]` → installed + cases + `DESIGN.md` |

`<role>` is the first segment of the skill name (`pm | ba | dev | tester | devops`). Installed path:
`<project>/.agents/skills/<name>/SKILL.md` (canonical) + symlink `<project>/.claude/skills/<name>` (constitution §C).

## References to load
| Situation | File |
| --- | --- |
| Naming, shape, role boundary of core, override and custom skills | [references/constitution.md](references/constitution.md) |
| `scan` routing, `override`, `custom`, `edit` | [references/evolve.md](references/evolve.md) |
| `doctor` | [references/doctor.md](references/doctor.md) |
| `export`, `import` | [references/share.md](references/share.md) |
| Blank project skill | [templates/project-skill.template.md](templates/project-skill.template.md) |
| Any console block or `.howl/` document | `pm-orchestrate` references/format.md |

Load only the file you need.

## Rules
1. Candidate = a cluster of ≥3 cases (`confidence: 0.7`, not deprecated, not evolved) **or** one case with
   `recurrence ≥ 2` and `confidence: 0.7`. Rank by recurrence × confidence, show ≤5; none → `evolve: no candidate`.
2. Runs outside a feature run: no ledger; the user's confirm and the `[Y/E/N]` answer are the only gates. Nothing is
   installed on silence or as part of another command.
3. Every name and file follows [references/constitution.md](references/constitution.md); a name that fits none of
   its shapes is refused.
4. Role boundary: a role drafts only skills whose name starts with its own role, and overrides only core skills of
   its own role. The PM never drafts another role's skill; it briefs that role (a subagent or a `pm-herdr` pane).
5. An override never touches a protected rule (constitution §B); each `supersedes` fragment is a verbatim ≤80-char
   slice of the core rule.
6. After install: member cases get `status: evolved` and `source` += `skill <name>`; their index rows are rewritten.
7. Refuse to overwrite an installed skill of the same name unless the user says so.
8. `doctor` reads and reports first; it deletes or edits a project skill only after the user picks it per row, and
   never edits a core skill or commits.
9. A cluster whose members are all `scope: stack` → add `upstream candidate: <name>` to the report; a human may fold
   it into the core plugin. Nothing is sent.
10. `import` runs the `doctor` checks against this project's core skills before the `[Y/E/N]`; a row verdict
    `orphan`, `malformed name` or `role breach` is never installed. `export` never includes drafts, commits or sends.

## Done report (< 30 lines)
One block headed `### Done — evolve` (or `### Done — doctor`, `### Done — export`, `### Done — import`):
- Command · candidates shown / chosen, or skills checked.
- Route table `case · role · core · route · reason` (`scan`), or the doctor table, or the import table.
- Draft path · installed name (or draft only); upstream candidates.
- Last line, one line: `evolve: <installed <name> | drafted | nothing>` or `doctor: ok | n items need you`, or
  `export: <n> skills, <m> cases → <bundle>`, or `import: installed <n> · skipped <m> · blocked <k>`.
