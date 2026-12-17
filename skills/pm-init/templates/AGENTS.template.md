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

## Documentation and changelog

- The project wiki starts at `.howl/index.html`; `dev-docs` writes it.
- Every change updates the wiki pages that cite the files it changed (`dev-docs`) and adds a bullet under
  `## [Unreleased]` in `CHANGELOG.md`; a change nobody sees goes under `### Internal`.
- Before committing: `wiki.mjs build` (howls-lib), stage its output, then `wiki.mjs check --staged` must exit 0;
  the pre-commit hook runs the same check when installed.
- Inside a `pm-orchestrate` run the docs pass does both once, before Gate 2: a worker with a brief leaves the wiki
  and `CHANGELOG.md` alone.
- Releases go only through `devops-release`: it bumps the version, finalizes the changelog and runs
  `release.mjs verify` before the tag.

## Repo constraints

- Never commit, push, deploy, publish or tag unless asked.

## Running and verifying

- <caveats only — filled by `pm-init context` from README / `.howl/dev/project.md`; anything derivable from the repo
  is left out>

## Known pitfalls

- <promoted by `pm-case-study promote`; empty until a case earns a line>
<!-- /howl:context -->
