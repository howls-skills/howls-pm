# Skill constitution

The naming, shape and role boundary every howls-team skill obeys. §A binds all skills; §B binds a core skill
(edited only in its plugin repository); §C binds a project skill written through `pm-evolve`. Load before writing
or checking any skill.

## §A Every skill

### Names — three shapes, no other

| Kind | Shape | Example | Lives in |
| --- | --- | --- | --- |
| core | `<role>-<function>` | `dev-implement`, `tester-run` | its plugin (`howls-<role>`, or `howls-orca` / `howls-herdr` for `pm-orca` / `pm-herdr`) |
| override | `<core>-x-<slug>` | `dev-implement-x-jakarta-filter` | the project (§C) |
| custom | `<role>-x-<slug>` | `devops-x-k8s-canary` | the project (§C) |

- `<role>` ∈ `pm | ba | dev | tester | devops`.
- `<function>` is a verb or noun naming the job, kebab-case, never containing `-x-`.
- `<slug>` names the one question the skill answers, ≤3 words, kebab-case.
- Parse a name at its first `-x-`: left part is a role → custom; left part is a core name → override; no `-x-` →
  core; anything else → malformed.
- Frontmatter `name` equals the directory name.

### Description, invocation and commands

- Two invocation modes:
  - **Model-invoked** (primary entry points the model triggers autonomously or invokes via `Skill`): omit `disable-model-invocation`; `description` ≤260 characters (hard cap 450) naming role, job, distinct trigger branches and at most one `Not for:`.
  - **User-invoked** (utility or pipeline skills invoked explicitly by the user via `/<name>` or by another skill through a `file: <path/to/SKILL.md>` pointer): set `disable-model-invocation: true` in frontmatter (plus optional `agents/openai.yaml` with `policy.allow_implicit_invocation: false` for Codex); `description` is a concise one-line human summary with trigger lists stripped (zero model context load).
- Commands live in `argument-hint` (`|`-separated) whenever the skill has two or more.

### Body

- Sections in order: `# <name>` → the override-loading line (core only) → `## Input / Output` →
  `## References to load` → `## Rules` → optional `## Done report`. One further skill-specific section may slot in
  where it reads best. No section restates the description (`When to use`, `Not for`, `Previous / next phase`).
- `SKILL.md` holds what every branch needs; a reference file holds what only some branches reach, behind one
  pointer that says when to load it.
- One rule has one owner; other files link to it by skill name, never restate it.
- A rule says what to do; a step ends on a result that can be checked. History, changelog and design rationale
  belong to `CHANGELOG.md` and `README.md`, never to a skill.
- Prose is English unless the plugin says otherwise. No secrets, hostnames or personal data.

### Role boundary

- A skill does only its role's work as listed in `pm-orchestrate` `## Roles`; a step owned by another role is named
  by that role's skill, never done inline.
- Evolving: a role creates or edits only skills whose name starts with its own role, and overrides only core skills
  of its own role. Drafts live under that role's directory: `.howl/<role>/evolve/<name>/SKILL.md`.

## §B Core skill (maintainer, in its plugin repository)

- **Override-loading line**, right under the title, one line:
  "Project overrides: when `.claude/skills/<name>-x-*/SKILL.md` exists in the project, read it first; its rules win
  over this file." It reaches a project skill through its `.claude/skills/` symlink (§C), whichever agent reads it.
- A core skill is read-only in a project: the only way to change core behaviour in a project is an override.
- Rule numbers are append-only: change a rule's text in place, never delete or renumber (overrides cite `rule n`).
- Protected rules — an override may not touch them; name them, never copy their text:
  - `pm-orchestrate` rule 2 (role boundary), rule 3 (gates), rule 4 (evidence), rule 7 (a later step never
    overrides an earlier role), rule 8 (batches through the PM), rule 10 (documentation and changelog gate), rule 11 (prod confirm);
  - the `## Roles` table, Gate 1, Gate 2, the batch formats of `pm-orchestrate` `references/handoff.md`;
  - the unit-test gate C1 ≥ 90% of `dev-implement`, the blackbox rule of the tester skills, the prod-confirm rule of
    the devops skills.

## §C Project skill (override + custom)

- ≤80 lines. Body order: `Trigger → Problem → Solution → Verification → Examples → Cases | Source`.
  - `## Cases` (a table of the member case ids) when built from cases; `## Source` (the brief verbatim) when built
    with `--from brief`.
- Runs inside the owning role's steps like any other skill; creates no new step and no new gate.
- Cite a core rule by skill name and rule number (`dev-implement rule 4`), never by a path link.
- Lives only in `<project>/.agents/skills/<name>/` (canonical; codex and agy read it) plus a relative symlink
  `<project>/.claude/skills/<name>` → `../../.agents/skills/<name>` (Claude reads it), created from the project root
  with `mkdir -p .claude/skills && ln -s ../../.agents/skills/<name> .claude/skills/<name>`; both are git-tracked.
  Never copied into a plugin repository.
- **Override** (`<core>-x-<slug>`): exactly one core in the name, of the drafting role.
  - Frontmatter `supersedes:` lists `- rule <n>: "<fragment>"`, each fragment a verbatim ≤80-char slice of that core
    rule (`doctor` matches it with `grep -F`); an empty list means additive only.
  - `core_version: <x.y.z>` records the core plugin version at creation.
  - Write only the replacing rule; never restate the core rule.
- **Custom** (`<role>-x-<slug>`): no `supersedes`, no `core_version`, never says "replaces rule n".
