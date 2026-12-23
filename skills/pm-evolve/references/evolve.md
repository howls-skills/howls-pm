# Evolve: route, draft, approve, install

Load for `scan`, `override`, `custom` and `edit`. A proven case or cluster becomes one project skill owned by one
role, so the next run loads a single skill instead of the cases. Shape and naming:
[constitution.md](constitution.md).

## 1. Candidates (`scan`)

From `.howl/pm/study/cases/`, `confidence: 0.7`, `status` neither `deprecated` nor `evolved`:

- a **cluster** of ≥3 cases sharing an `area` (or ≥2 `tags` across every member) that answer one question a future
  run will ask; or
- a **single case** with `recurrence ≥ 2`.

Rank by recurrence × confidence, show ≤5. `scan <area>` filters on `area`, `scan <tag>` on `tags`. A case belongs
to one project skill only. No candidate → `evolve: no candidate`.

## 2. Route

Owner map — the role and core whose rules the candidate is about:

| Case is about | Role | Core candidates |
| --- | --- | --- |
| `backend`, `frontend`, `ui`, `api`, `db` code | dev | `dev-implement` · `dev-bugfix` · `dev-review` · `dev-codemap` |
| SRS wording, business rules, architecture, ADRs, `.howl/ba/DESIGN.md` | ba | `ba-srs` · `ba-design` · `ba-ui` |
| `test` cases, test runs, evidence | tester | `tester-testcase` · `tester-run` · `tester-evidence` · `tester-report` |
| `build`, `infra`, CI, deploy, release, monitoring | devops | `devops-pipeline` · `devops-deploy` · `devops-release` · `devops-monitor` |
| `process`: planning, gates, routing, lessons, the `AGENTS.md` block | pm | `pm-orchestrate` · `pm-case-study` · `pm-init` · `pm-orca` / `pm-herdr` |

Pick the core whose SKILL.md actually holds the rule at issue. Route, first match wins:

1. Outside every core of the role (a project-only capability) → **custom** `<role>-x-<slug>`.
2. Contradicts or sharpens a rule of the core, and `rule <n>` + a verbatim fragment can be named → **override**
   `--for <core>` with that rule in `supersedes`.
3. The core is right but silent on this → **override** `--for <core>` with empty `supersedes` (additive; `doctor`
   checks for duplication once the core catches up).
4. No clear owner → **custom** for the role whose step hits the trigger.

Never route to a protected rule (constitution §B): such a candidate is reported as `upstream candidate` only.

Print one row per chosen candidate, then one question to confirm (accept / adjust):

```text
| case | role | core | route | reason |
| --- | --- | --- | --- | --- |
| backend-jakarta-filter | dev | dev-implement | override rule 4 | core example says `javax.*`, stack is `jakarta.*` |
| infra-k8s-canary | devops | — | custom | canary rollout is project-only |
```

## 3. Draft

The PM briefs the owning role (a subagent briefed as that role, or that role's `pm-orca` / `pm-herdr` pane) with the member
cases or the brief and [../templates/project-skill.template.md](../templates/project-skill.template.md). The role
writes `.howl/<role>/evolve/<name>/SKILL.md`:

- `name` = the directory name; `description` per constitution §A (≤450 characters): the members' Trigger tokens
  (exact error fragments, symptoms) + context markers (file types, commands, symbols) + one `Use when …` sentence
  + `Not for: <the core skill>`; third person. Two or more commands → `argument-hint`.
- Override: `supersedes` and `core_version` (the core plugin's current version, see [doctor.md](doctor.md) §1).
- Body per constitution §C, ≤80 lines; every Solution step traceable to a case id or the brief; no secrets or
  hostnames; every Trigger bullet greppable.
- Language: English when every member is `scope: stack`, else the language of the cases; frontmatter English.

The PM checks the draft against the constitution and the role boundary (pm-evolve rule 4), then prints the path and
the file.

## 4. Approve

One question: install into `<project>/.agents/skills/` (+ `.claude/skills/` symlink) — `[Y]es · [E]dit · [N]o`.
When a member case is replayable ([probe.md](probe.md) §1), print one line above the question:
`probe available: probe <name> (≤2 slices, 3 workers each)`; after a probe, print its verdict line there instead.

- `Edit` → the role applies the user's change to the draft; ask again.
- `No` → keep the draft, do nothing else.

## 5. Install

After `Yes`: `bash <SKILL_DIR>/scripts/install_skill.sh <name> --root <project>` prints the plan (copy, symlink per
constitution §C, member cases from the draft's `## Cases` → `status: evolved`, `source` += `skill <name>`; a
`--from brief` skill touches no case); rerun with `--apply`. It refuses an installed name (exit 1) — add `--force`
only when the user says so. Its last line is the reply line `evolve: installed <name> (n cases | brief)`; suggest
`doctor` after the next core upgrade.

Core skills load the override automatically through their override-loading line.

## 6. Edit

`edit <name>` copies `<project>/.agents/skills/<name>/` back to `.howl/<role>/evolve/<name>/`, the owning role
applies the change (a rename stays within the same role and one of the two project shapes), §4 approves, §5.1
copies back. On a rename, remove the old directory and its symlink only after the new one is installed.
