# Share: export and import project skills

Load for `export` and `import`. Moves installed project skills (and their member cases) between projects, or into a
backup and back. A bundle is a plain directory; zip it yourself to send it. Shape and naming:
[constitution.md](constitution.md).

## Bundle

```text
<bundle>/
  manifest.md          # header + one row per skill
  skills/<name>/       # the installed skill directory, copied whole
  cases/<id>.md        # member cases listed under ## Cases (none for a --from brief skill)
```

`manifest.md`:

```text
# Project skills bundle
exported: <yyyy-mm-dd> · core versions: <core>@<x.y.z>, …

| name | kind | core | core_version | cases |
| --- | --- | --- | --- | --- |
| dev-implement-x-jakarta-filter | override | dev-implement | 2.1.0 | backend-jakarta-filter, backend-jakarta-servlet |
| devops-x-k8s-canary | custom | — | — | brief |
```

## 1. Export (`export [<name>...|all] [--to <dir>]`)

1. Select from `<project>/.claude/skills/*-x-*/` — the named skills, or every one for `all` (default). Drafts under
   `.howl/*/evolve/` are never exported.
2. Parse each name per constitution §A; a malformed name is skipped and reported.
3. Scan each skill and member case for secrets, hostnames, personal data (tokens, `password`, URLs, IPs, emails);
   a hit is shown to the user with the line, and the skill is exported only if they say so.
4. Write the bundle to `--to <dir>`, default `.howl/pm/exports/skills-<yyyy-mm-dd>/` (append `-2`, `-3` when it
   exists). Member case ids come from the skill's `## Cases` table; a missing case file is reported, not fatal.
   Core versions: [doctor.md](doctor.md) §1.
5. Nothing is committed or sent. Reply line: `export: <n> skills, <m> cases → <bundle>`.

## 2. Import (`import <bundle> [<name>...] [--force]`)

1. Read `manifest.md`; every row needs `skills/<name>/SKILL.md` with frontmatter `name` = `<name>`. A name that
   fits no constitution shape, or a row without its directory, is `blocked`. `<name>...` limits the import.
2. Check each skill against the core skills installed in this project, exactly as [doctor.md](doctor.md) §1 + §3
   (member cases are read from `<bundle>/cases/`). Action per row:
   - `orphan`, `malformed name`, `role breach` → `blocked` (never installed);
   - `conflict`, `stale citation`, `missing hint` → `install`, flagged `edit after`;
   - `applies` / `duplicate` → `install` (`duplicate`: suggest skipping, the core already covers it);
   - `<project>/.claude/skills/<name>/` exists → `exists` (skipped unless `--force` or the user says so).
3. Print `skill · kind · core · verdict · action`, then one question: `[Y]es · [E]dit (drop or force rows) · [N]o`.
   Bundle `core_version` ≠ installed version is evidence in the row, not a verdict.
4. After `Yes`:
   - copy `<bundle>/skills/<name>/` to `<project>/.claude/skills/<name>/`;
   - for each member case of an installed skill: id absent in `.howl/pm/study/cases/` → copy it with
     `status: evolved` and `source` += `import <bundle dir name>`, and add its index row (format:
     `pm-case-study`); id present → keep the local case, report `case kept <id>`.
5. Reply line: `import: installed <n> · skipped <m> · blocked <k>`; rows flagged `edit after` →
   `pm-evolve edit <name>`; suggest `doctor`.
