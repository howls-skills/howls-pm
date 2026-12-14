# Doctor

Load for `doctor [<dir>]`. `<root>` = the project dir (default cwd). Checks every project skill against the core
skills installed now. Reads and reports first; nothing is written until the user picks a decision per row.

## Run

`python3 <SKILL_DIR>/scripts/doctor.py [--dir <root>]` (needs the `howls-lib` skill: `find-skill.sh`) prints the
table `skill · kind · core · verdict · evidence · decision`, a `drafted, not installed (n)` line for drafts under
`.howl/*/evolve/`, and `doctor: ok | n items need you` last (exit 0 | 1). Then add your judgement:

- **duplicate** is a token heuristic: open the core lines holding the evidence tokens; when the core does not really
  cover the skill's rule, change the row to `applies` and say why.
- **role breach** is not scripted: read each body against constitution §A role boundary; a hit replaces the verdict.
- `core_version a ≠ installed b` is evidence, never a verdict.

## 1. Core location and version

Core: first hit of `../howls-lib/scripts/find-skill.sh <core> --root <root>` (project `.agents/skills`,
`.claude/skills`, then the user and plugin roots; highest version inside a plugin cache). Version: the `"version"` of
the nearest `.claude-plugin/plugin.json` at most three directories above that SKILL.md, else frontmatter
`metadata.version`, else `unknown`.

## 2. Project skills

`<root>/.agents/skills/*-x-*/` and `<root>/.claude/skills/*-x-*` (layout: constitution §C). Left of the first `-x-`:
a role → **custom**; a core name → **override**; anything else, or frontmatter `name` ≠ directory → `malformed name`.

## 3. Checks (what the script decides; `import` applies the same to a bundle)

**Override**, first failing verdict wins: **orphan** (no core of that name) → **conflict** (a `supersedes` fragment
`- rule <n>: "<fragment>"` no longer found verbatim in the core SKILL.md) → **duplicate** (≥2 distinct match tokens of
the member cases under `## Cases` — their `tags` and the backticked terms of their `Rule`, plain single words and
skill names excluded — found in the core SKILL.md or its `references/*.md`) → **applies**.

**Custom**: **stale citation** — cites `<core> rule <n>` with `<n>` above the count of top-level `## Rules` items.

**Every project skill**: **old layout** (`.claude/skills/<name>` is a real directory) · **broken link** (symlink to
nothing) · **missing link** (`.agents/skills/<name>/` without the symlink) · **missing hint** (≥2 commands in
`## Input / Output` and no matching `argument-hint`) · **role breach** (judged, see Run).

## 4. Verdict → decision

| Verdict | Meaning | Suggestion |
| --- | --- | --- |
| `applies` | override still targets a live core rule / custom citations valid | keep (no prompt) |
| `conflict` | a `supersedes` fragment is gone from the core | edit (re-anchor to the new rule) |
| `duplicate` | the core now covers this | delete |
| `orphan` | the overridden core is gone | delete |
| `stale citation` | cites a rule number the core no longer has | edit |
| `malformed name` | not one of the constitution shapes | edit (rename) or delete |
| `missing hint` | ≥2 commands without a matching `argument-hint` | edit |
| `role breach` | crosses the role boundary | edit or delete |
| `old layout` | real directory in `.claude/skills/` | move |
| `broken link` | `.claude/skills/<name>` points nowhere | fix |
| `missing link` | canonical dir without the Claude symlink | fix |

Every non-`applies` row goes into one question with keep / edit / delete (or move / fix) per row.

- `edit` → `pm-evolve edit <name>`.
- `move` → `mkdir -p .agents/skills && git mv .claude/skills/<name> .agents/skills/<name>`, then the symlink per
  constitution §C.
- `fix` → `missing link`: create the symlink; `broken link`: remove it, then recreate it when `.agents/skills/<name>/`
  exists (else report `orphan link removed`).
- `delete` → remove `<root>/.agents/skills/<name>/` and the symlink `<root>/.claude/skills/<name>`; each member case gets `status: resolved`,
  `source` += `upstream <core>`, its index row rewritten.
- `keep` → nothing.
