---
name: pm-init
description: 'PM role: installs the managed project context into a repo so every agent session starts on the
  howls-team workflow — creates the missing `.howl/` skeleton, splices a managed block between
  `<!-- howl:context -->` markers into `AGENTS.md` (how to work here, repo constraints, running caveats, known
  pitfalls) and an `@AGENTS.md` import block into `CLAUDE.md`, never touching text outside the markers, and installs
  the Playwright MCP wrapper (`.howl/bin/playwright-mcp.sh`, a persistent Chrome profile per project) into
  `.mcp.json`; a re-run is a no-op. Use when a repo has no `howl:context` block yet, or to refresh it after a plugin upgrade; triggers
  include "init project", "setup AGENTS.md", "pm-init context", "khởi tạo dự án". Commands: `context [<dir>]`.
  Not for: mapping the codebase (dev-codemap), writing DESIGN.md (ba-ui), recording lessons (pm-case-study),
  project skills (pm-evolve), running a feature (pm-orchestrate).'
argument-hint: "context [<dir>]"
---
# pm-init

Project overrides: when `.claude/skills/pm-init-x-*/SKILL.md` exists in the project, read it first; its rules win
over this file.

Lays down the files that route any agent (Claude Code through `CLAUDE.md`, other tools through `AGENTS.md`) into
the howls-team workflow. Everything it writes lives between the `howl:context` markers or in a `.howl/` file that
did not exist; the user's own text is never rewritten.

## When to use
- A repo has no `<!-- howl:context -->` block in `AGENTS.md` (`pm-orchestrate` suggests this at step 0).
- After a howls-pm upgrade, to refresh the block from the new template.
- Not for: scaffolding a new codebase, the project map (`dev-codemap`), `DESIGN.md` (`ba-ui`).

## Input / Output
| Command | Input | Output |
| --- | --- | --- |
| `context [<dir>]` | A repo directory (default: the repo root of the cwd) | `.howl/` skeleton, `AGENTS.md` block, `CLAUDE.md` import block, Playwright wrapper + `.mcp.json` entry, done report |

- `.howl/` skeleton, each file created only when absent:
  - `.howl/pm/runs/done/INDEX.md` (empty; keeps the archive directory tracked).
  - `.howl/pm/study/index.md` from `pm-case-study`'s `templates/index.template.md`.
- `AGENTS.md` block: [templates/AGENTS.template.md](templates/AGENTS.template.md), the part from
  `<!-- howl:context -->` to `<!-- /howl:context -->` inclusive.
- `CLAUDE.md` import block, exactly four lines:

```md
<!-- howl:context -->
<!-- Managed by pm-init · working rules live in AGENTS.md; edit outside the markers only. -->
@AGENTS.md
<!-- /howl:context -->
```

## References to load
| Situation | File |
| --- | --- |
| Building the `AGENTS.md` block or a new `AGENTS.md` | [templates/AGENTS.template.md](templates/AGENTS.template.md) |
| Creating `.howl/pm/study/index.md` | `pm-case-study` templates/index.template.md |
| Installing the Playwright wrapper | [templates/playwright-mcp.sh](templates/playwright-mcp.sh) |

## Splice

### Build the block
1. Take the template text from the open marker to the close marker, both included.
2. Provenance line: `<YYYY-MM-DD>` → today (ISO); `<sha>` → `git -C <dir> rev-parse --short HEAD`, or `none` when the
   repo has no commit.
3. `## Running and verifying`: replace the placeholder with caveats only — non-obvious prerequisites, env vars,
   ports, services that must run, commands that differ from the manifest — read from `README.md` and
   `.howl/dev/project.md` when present. Admission test: derivable by reading the repo → leave it out. Nothing left
   → `- none yet`.
4. `## Known pitfalls`: when the target already has a block, copy its `## Known pitfalls` lines verbatim (every
   line from the heading to the close marker, heading excluded); otherwise `- none yet`.
5. New `AGENTS.md` only: title line = the template title with `<project>` → the basename of `<dir>`.

### Write it (per file, `AGENTS.md` first, then `CLAUDE.md`)
Count lines equal to `<!-- howl:context -->` (open) and `<!-- /howl:context -->` (close):

| State | Action | Status |
| --- | --- | --- |
| File absent | Write title line, one blank line, the block, trailing newline | `created` |
| open = 0 and close = 0 | Ensure the file ends with a newline, append one blank line + the block + newline | `block appended` |
| open = 1, close = 1, open before close | Current block equals the new one, ignoring the provenance line → write nothing | `block up to date` |
| same, but they differ | Replace from open marker to close marker inclusive with the new block | `block refreshed` |
| anything else | Write nothing to this file; tell the user to fix the markers by hand | `unbalanced markers — fix by hand` |

- The `CLAUDE.md` title for a new file is the same title line as `AGENTS.md`.
- A `CLAUDE.md` with unbalanced markers never blocks `AGENTS.md`, which was spliced first.

## Playwright wrapper
The fallback browser channel, used when Orca is not running (Orca's embedded browser comes first). Every Playwright
use in the project (`tester-run`, `tester-evidence`, `pm-bug-sync` browser channel) goes through one MCP server that
runs on a persistent Chrome profile per project: `~/.howl/playwright-profiles/<project>` (`$HOWL_PW_PROFILES`
overrides the base; `$HOWL_PW_PROFILE` pins the name), or `<project>-2`, `-3` … while another session holds it.
`<project>` is the main repo's name, the same from a worktree. Logins survive between runs; profiles are never
deleted. Claude gets the server through the project `.mcp.json` written here; codex and agy get the same server at
user scope from the marketplace repo's `install.sh --playwright`, which installs the wrapper at
`~/.howl/bin/playwright-mcp.sh`.

1. `.howl/bin/playwright-mcp.sh` absent → copy [templates/playwright-mcp.sh](templates/playwright-mcp.sh) there and
   `chmod +x`; present and identical → `wrapper up to date`; present and different → show the diff, replace after
   the user confirms (`wrapper refreshed`).
2. `.mcp.json`: parse it (absent → `{}`; invalid JSON → write nothing, `invalid .mcp.json — fix by hand`). Set only
   `mcpServers.playwright` = `{"command":"bash","args":[".howl/bin/playwright-mcp.sh"]}`; every other key and server
   stays as is, 2-space indent. Already equal → `entry up to date`; another `playwright` entry → show both, replace
   after the user confirms.
3. Anything written here → tell the user to restart Claude so it loads `.mcp.json`; `bash .howl/bin/playwright-mcp.sh
   --self-check` tests the locking without starting a browser.

## Rules
1. Never overwrite: `.howl/` files are created only when absent (the wrapper is refreshed only after a diff and a
   yes); text outside the markers stays byte-identical; `.mcp.json` changes only `mcpServers.playwright`.
2. Show the diff (new file content, or the old block vs the new block) for each file before writing it; write after
   the user confirms. `block up to date` shows nothing and asks nothing.
3. A re-run on an unchanged repo is a no-op: every file reports `block up to date` (wrapper and `.mcp.json`
   `up to date`) and no byte changes. The
   provenance line alone never triggers a refresh.
4. Legacy pitfalls: a `## Pitfalls` section in `CLAUDE.md` outside the markers (written by older `pm-case-study
   promote`) → propose moving its `- …` lines into `## Known pitfalls` of the `AGENTS.md` block and deleting the
   section. Ask first; on no, leave it untouched and say so in the report. This is the only edit outside the
   markers, and only with consent.
5. Never fill a section from guesses: no stack, command or caveat that is not read from the repo.
6. Never run builds, tests or dev servers; never commit, stage, push or tag.
7. Stack-agnostic: the template names skills and `.howl/` paths only, never a language, framework or project name.

## Done report (< 30 lines)
`### Done — init`

- `.howl/`: n files created, m already present (paths).
- `AGENTS.md: created | block appended | block refreshed | block up to date | unbalanced markers — fix by hand`.
- `CLAUDE.md:` same statuses.
- Playwright: `wrapper created | refreshed | up to date` · `.mcp.json: entry added | replaced | up to date | invalid`;
  restart Claude when anything was written.
- Legacy pitfalls: moved n lines | kept (user said no) | none.
- Next: `dev-codemap` when `.howl/dev/project.md` is missing; `pm-orchestrate` for the first run.
