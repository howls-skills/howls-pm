# <project> — agent guide

<!-- howl:context -->
<!-- Managed by pm-init · generated <YYYY-MM-DD> from <sha> · edit outside the markers only. CLAUDE.md imports this file. -->
## How to work here

- Any feature, bug fix, refactor or review request: invoke `pm-orchestrate` first; it sizes, plans and gates the run.
- An open ledger in `.howl/pm/runs/*.md` means a run is unfinished: resume it per `pm-orchestrate`; do not re-plan.
- Read `.howl/dev/project.md` before exploring the code; when it is missing, run `dev-codemap`.
- Run `pm-case-study recall` (or check `.howl/pm/study/index.md`) before touching an area listed there.
- UI work: read `.howl/ba/DESIGN.md` first. Only `ba-ui` (howls-ba) writes it; it starts empty and grows as screens land.
- Project skills live in `.agents/skills/<core>-x-*` (override) and `<role>-x-*` (custom), symlinked into
  `.claude/skills/`, per `pm-evolve`.
  - Never edit a core skill copy in place.
- Principles: YAGNI, KISS, DRY, SOLID.
- Commands (lint, typecheck, build, test, coverage) come from `.howl/config.yaml` `commands:`, else from the repo.
  Never guess a command.

## Repo constraints

- Never commit, push, deploy, publish or tag unless asked.

## Running and verifying

- <caveats only — filled by `pm-init context` from README / `.howl/dev/project.md`; anything derivable from the repo
  is left out>

## Known pitfalls

- <promoted by `pm-case-study promote`; empty until a case earns a line>
<!-- /howl:context -->
