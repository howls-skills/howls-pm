# Doctor

Load for `doctor [<dir>]`. `<root>` = the project dir (default cwd). Checks every project skill against the core
skills installed now. Reads and reports first; nothing is written until the user picks a decision per row.

## 1. Locate a core skill and its version

Find the core's SKILL.md by its frontmatter name, first hit in this order:

```sh
for d in "<root>/.agents/skills" "<root>/.claude/skills" "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/plugins/cache" "$HOME/.claude/skills" "$HOME/.agents/skills"; do
  grep -rlx --include=SKILL.md "name: <core>" "$d" 2>/dev/null
done | sort -V | tail -1
```

Installed core version: the `"version"` of the nearest `.claude-plugin/plugin.json` above that file (walk up at most
three directories), else the SKILL.md frontmatter `metadata.version`, else `unknown`.

## 2. Project skills

Glob `<root>/.agents/skills/*-x-*/SKILL.md` and `<root>/.claude/skills/*-x-*` (layout: constitution §C). Parse each directory name per constitution §A:

- left of the first `-x-` is a role (`pm | ba | dev | tester | devops`) → **custom** of that role;
- left of the first `-x-` is a core name → **override** of that core;
- anything else, or frontmatter `name` ≠ directory → verdict `malformed name`.

Drafts under `.howl/*/evolve/` not yet installed → report `drafted, not installed (n)`; not a verdict.

## 3. Checks

**Override** (first failing verdict wins):

1. **orphan** — §1 finds no core of that name.
2. **conflict** — a `supersedes` fragment no longer matches: for each `- rule <n>: "<fragment>"`,
   `grep -F -- "<fragment>"` the core SKILL.md; any fragment absent → `conflict`. Empty `supersedes` skips this.
3. **duplicate** — the core absorbed the behaviour: collect the match tokens of every member case under `## Cases`
   (its `tags` and the nouns of its `Rule`, from `.howl/pm/study/cases/<id>.md`); `grep -F` each against the core
   SKILL.md and its `references/*.md`; ≥2 distinct tokens found → `duplicate`.
4. Otherwise → **applies**. `core_version` ≠ installed version is evidence, not a verdict.

**Custom**:

- **stale citation** — cites `<core> rule <n>` with `<n>` greater than the count of top-level `## Rules` items in
  that core; otherwise **applies**.

**Every project skill**:

- **old layout** — `.claude/skills/<name>` is a real directory, not a symlink.
- **broken link** — `.claude/skills/<name>` is a symlink whose target is missing.
- **missing link** — `.agents/skills/<name>/` has no `.claude/skills/<name>` symlink.

- **missing hint** — the skill documents ≥2 commands (description or `## Input / Output`) and has no `argument-hint`,
  or the two lists differ.
- **role breach** — an override whose core belongs to another role than its name's role, or a body that does
  another role's work (constitution §A role boundary).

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

Print one row per skill: `skill · kind · core · verdict · evidence · decision`. Every non-`applies` row goes into
one question with keep / edit / delete (or move / fix) per row.

- `edit` → `pm-evolve edit <name>`.
- `move` → `mkdir -p .agents/skills && git mv .claude/skills/<name> .agents/skills/<name>`, then the symlink per
  constitution §C.
- `fix` → `missing link`: create the symlink; `broken link`: remove it, then recreate it when `.agents/skills/<name>/`
  exists (else report `orphan link removed`).
- `delete` → remove `<root>/.agents/skills/<name>/` and the symlink `<root>/.claude/skills/<name>`; each member case gets `status: resolved`,
  `source` += `upstream <core>`, its index row rewritten.
- `keep` → nothing.
