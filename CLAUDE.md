# howls-pm

Standalone Claude Code plugin (5 skills in `skills/`: `pm-orchestrate`, `pm-case-study`, `pm-evolve`, `pm-bug-sync`, `pm-init`); the `howls-skills` marketplace lives in its own repo: https://github.com/howls-skills/howls-skills-marketplace (backup on scm.howlpendragon.io.vn). Skills are installed with that repo's `install.sh`.

## Version source

- `.claude-plugin/plugin.json` → `version`.
- After a release: sync the `version` of the `howls-pm` entry in the marketplace repo's `.claude-plugin/marketplace.json`.

## Version bump + changelog rules (mandatory)

- Every commit that changes content ⇒ the same commit bumps the version and adds a `CHANGELOG.md` entry. No bump when only `CLAUDE.md` or `.gitignore` change.
- Semver: patch = fix, docs, refactor without behaviour change; minor = new skill/reference/template/feature, backward-compatible behaviour change; major = renamed skill, `.howl/` path, ledger/case/index format, default behaviour.
- Several changes in one commit ⇒ take the highest level, bump once.
- Changelog entry: `## [x.y.z] - YYYY-MM-DD` (today, ISO), groups `### Added / Changed / Fixed / Removed`, each line says what changes for the user.
- Before committing, check that relative links between files still resolve; after editing a script under `skills/*/scripts/` run its `--self-check` (`export_bugs.py` needs openpyxl; the Python scripts, `set_status.sh` and `run_scan.sh` need `HOWLS_LIB` pointing at `howls-lib/scripts` when howls-lib is not installed beside the skills).
- After committing: `git tag v<version>`.

## Conventions

- Language: skill content (SKILL.md, references, templates) and CLAUDE.md in English; README and CHANGELOG follow DOC_LANG (Vietnamese, full diacritics); commit messages follow Conventional Commits, in Vietnamese.
- `SKILL.md` ≤ 200 lines; details go to `references/`, samples to `templates/`.
- No project names, URLs, people's names, machine-specific paths or specific tech stacks in a skill: commands and structure come from the user's repo or `.howl/config.yaml`.
- Skill names follow the constitution `skills/pm-evolve/references/constitution.md` (`<role>-<function>`, role `pm|ba|dev|tester|devops`); other plugins are referenced by name: `pm-orchestrate`, `pm-case-study`, `pm-evolve`, `pm-bug-sync`, `pm-init` (howls-pm); `pm-orca` (howls-orca, primary pane executor); `pm-herdr` (howls-herdr, deprecated: bug fixes only); `ba-srs`, `ba-design`, `ba-ui` (howls-ba); `dev-codemap`, `dev-implement`, `dev-bugfix`, `dev-review`, `dev-docs` (howls-dev); `tester-testcase`, `tester-run`, `tester-evidence`, `tester-report` (howls-tester); `devops-pipeline`, `devops-deploy`, `devops-release`, `devops-monitor` (howls-devops).
- The canonical role table is `pm-orchestrate` `## Roles`; every core skill has the override-loading line `.claude/skills/<name>-x-*` right under its title.
- A rule lives in exactly one skill; elsewhere link to it by skill name.
