---
name: pm-init
description: 'Install managed howl:context block in AGENTS.md, @AGENTS.md import in CLAUDE.md, .howl/ skeleton, Playwright wrapper and, on a yes, the wiki pre-commit hook.'
disable-model-invocation: true
argument-hint: "context [<dir>]"
---
# pm-init

Project overrides: when `.claude/skills/pm-init-x-*/SKILL.md` exists in the project, read it first; its rules win
over this file.

Routes any agent (Claude Code through `CLAUDE.md`, other tools through `AGENTS.md`) into the howls-team workflow.
The deterministic work is [scripts/init_context.py](scripts/init_context.py) (needs `node` and the `howls-lib`
skill: `splice-marker.mjs`); this file keeps the judgement and the confirmations.

## Input / Output
| Command | Input | Output |
| --- | --- | --- |
| `context [<dir>]` | A repo directory (default: the repo root of the cwd) | `.howl/` skeleton, `AGENTS.md` block, `CLAUDE.md` import block, Playwright wrapper + `.mcp.json` entry, wiki pre-commit hook (on a yes), done report |

What the script writes: `.howl/pm/runs/done/INDEX.md` (empty) and `.howl/pm/study/index.md` (from `pm-case-study`
templates) when absent; the `AGENTS.md` block from [templates/AGENTS.template.md](templates/AGENTS.template.md)
(provenance date + short sha, `## Known pitfalls` copied from the current block); the four-line `CLAUDE.md` import
block; [templates/playwright-mcp.sh](templates/playwright-mcp.sh) as `.howl/bin/playwright-mcp.sh`;
`mcpServers.playwright` in `.mcp.json`. The wiki pre-commit hook is written by `howls-lib` `wiki.mjs hook`
(`<lib>` below = the `howls-lib` `scripts/` directory: `$HOWLS_LIB`, else `../howls-lib/scripts` from this skill).

## References to load
| Situation | File |
| --- | --- |
| Reading or changing the `AGENTS.md` block text | [templates/AGENTS.template.md](templates/AGENTS.template.md) |
| Profile naming and locking of the Playwright wrapper | header of [templates/playwright-mcp.sh](templates/playwright-mcp.sh) |

## Run
1. **Running and verifying** (judgement): read `README.md` and `.howl/dev/project.md` when present; write caveats
   only — non-obvious prerequisites, env vars, ports, services that must run, commands that differ from the
   manifest — as `- ` lines into a scratch file. Admission test: derivable by reading the repo → leave it out.
   Nothing left → skip the file (the script keeps the current section, else `- none yet`).
2. `python3 <SKILL_DIR>/scripts/init_context.py --dir <dir> --plan [--running <file>]` — prints every diff and one status per
   item, writes nothing. Also run `node <lib>/wiki.mjs hook` (prints the pre-commit lines it would add, changes
   nothing; no `wiki.mjs` in `<lib>` → skip the hook item and report `hook: no wiki.mjs`). Show both to the user.
3. Ask once, covering every item the plan flags:
   - `wrapper: differs` → replace? yes adds `--replace-wrapper`;
   - `.mcp.json: other playwright entry` → replace? yes adds `--replace-mcp`;
   - `legacy pitfalls: n lines` (a `## Pitfalls` section in `CLAUDE.md`, written by older `pm-case-study promote`)
     → move into `## Known pitfalls` of the `AGENTS.md` block? yes adds `--move-legacy`; no → report `kept`;
   - the hook output shows a change → install the wiki pre-commit hook? yes → `node <lib>/wiki.mjs hook --apply`.
4. On yes: same command with `--apply` and the chosen flags. Nothing to write (`init: plan — 0 change(s)`) → skip.

Statuses per file: `created` · `block appended` · `block refreshed` · `block up to date` (provenance line ignored)
· `unbalanced markers — fix by hand` (exit 1; tell the user, a bad `CLAUDE.md` never blocks `AGENTS.md`).
`.mcp.json: invalid .mcp.json — fix by hand` also exits 1. Anything written → tell the user to restart Claude;
`bash .howl/bin/playwright-mcp.sh --self-check` tests the profile locking without a browser.

## Rules
1. Never overwrite: the script creates `.howl/` files only when absent, keeps every byte outside the markers and
   every `.mcp.json` key except `mcpServers.playwright`; the wrapper and a foreign `playwright` entry are replaced
   only with the user's yes.
2. `--apply` (script or hook) only after the user saw its plan output and confirmed. All `up to date` → ask nothing.
3. A re-run on an unchanged repo is a no-op; the script proves it (`--self-check`).
4. The legacy `## Pitfalls` move is the only edit outside the markers, and only with consent.
5. Never fill a section from guesses: no stack, command or caveat that is not read from the repo.
6. Never run builds, tests or dev servers; never commit, stage, push or tag.
7. Stack-agnostic: the template names skills and `.howl/` paths only, never a language, framework or project name.

## Done report (< 30 lines)
`### Done — init` — copy the script's status lines:

- `.howl/`: n files created, m already present (paths).
- `AGENTS.md:` and `CLAUDE.md:` statuses.
- Playwright: `wrapper created | refreshed | up to date` · `.mcp.json: entry added | replaced | up to date | invalid`;
  restart Claude when anything was written.
- Legacy pitfalls: moved n lines | kept (user said no) | none.
- Hook: installed | refreshed | up to date | declined | print-only (the lines to add by hand) | no wiki.mjs.
- Next: `dev-codemap` when `.howl/dev/project.md` is missing; `dev-docs wiki init` when `.howl/index.html` is
  missing; `pm-orchestrate` for the first run.
