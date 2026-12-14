# Case rules

Load whenever a case is written, updated, matched or merged. Owns the case format, the taxonomy, confidence, both
gates, the dedupe tree, the index row and the `recall` matching order.

## Case file

- Path: `.howl/pm/study/cases/<id>.md`; blank: [../templates/case.template.md](../templates/case.template.md).
- Id: `<area>-<slug>` — `slug` kebab-case, ≤4 words naming the symptom or the rule, not the run
  (`build-stale-lockfile`, never `build-fix-from-monday`). The id never changes after creation.
- ≤25 lines including frontmatter.

### Frontmatter

| Key | Allowed values |
| --- | --- |
| `id` | `<area>-<slug>`, equals the file name |
| `type` | `bug` · `gotcha` · `lesson` · `pattern` · `decision` |
| `area` | `backend` · `frontend` · `ui` · `api` · `db` · `build` · `infra` · `test` · `process` |
| `stack` | the language, framework or tool the rule binds to (lowercase, as in the repo manifest), or `any` |
| `scope` | `project` (depends on this repo's code, data or team) · `stack` (true in any repo on that stack) |
| `tags` | 2–6 match keys: exact error fragment, file type, command, symbol |
| `confidence` | `0.3` · `0.7` |
| `recurrence` | integer ≥1 |
| `first_seen` / `last_seen` | `yyyy-mm-dd` |
| `source` | ≥1 of `srs <slug> §n` · `plan <slug> task n` · `commit <sha>` · `finding <file:line>` · `run <slug>` · `case <id>` · `user <yyyy-mm-dd>` |
| `status` | `open` · `resolved` · `promoted` · `evolved` · `deprecated` |
| `supersedes` | case id or empty |

- **`type`**: `bug` = wrong code; `gotcha` = correct-looking code that fails on this stack; `lesson` = process or
  behaviour; `pattern` = a working shape to reuse; `decision` = a ruling the next run will face again.
- **`status`**: `open` = fix not yet verified; `resolved` = verified; `promoted` = written to the project pitfalls by
  `promote`; `evolved` = folded into a project skill by `pm-evolve` (`source` names it); `deprecated` = superseded or wrong.

### Body

- **Trigger** — what a future run will see: exact error fragment, symptom, file types, symbols. Written for grep.
  A failure with no visible symptom (silent data leak, wrong totals) says `no visible symptom` first — that is
  the most important fact about it.
- **Root cause** — one sentence; the mechanism, not the timeline.
- **Fix** — ≤5 lines: the command, code pointer or config key. No diff dumps.
- **Sweep** — one grep/SQL command that finds other places with the same mechanism, or `none` when the cause
  is truly single-site. `dev-bugfix` runs it after the fix; recurrence of the bug is stopped here, not by the Fix.
- **Rule** — one imperative line naming the alternative (`Use X, not Y`; `Run A before B`). It is copied into the
  index and into the `AGENTS.md` known pitfalls on promote, so it must stand alone.
- **Evidence** — at most 3 refs, newest first (commit, test name, finding, `see <id>`); an update replaces the oldest.

## Confidence

| Value | Reached when |
| --- | --- |
| `0.3` | first observation; fix applied, not yet verified by a later run |
| `0.7` | the fix held in a later run (test, command, closed finding), or the trigger recurred and the same fix held |

Moves for a recalled case (the retro follow-through):

- Applied, trigger did not appear → one step up; add source `run <slug>`.
- Applied, trigger still appeared → root cause incomplete: update the case; confidence unchanged.
- Ignored, trigger bit again → `recurrence` +1, `last_seen`, Evidence `ignored in <slug>: <why>`; confidence unchanged.
- Irrelevant → nothing.
- Contradicted by evidence → `deprecated`; the replacement sets `supersedes`.

## Gates

**Significance** and **quality** are listed in the SKILL.md rules 2–3. Additionally for quality (`study.py lint` checks
every line below except the narrative, which it only warns on, plus index parity and secret/hostname patterns):

- The Trigger holds at least one greppable token.
- A `bug` or `gotcha` case has a Sweep command or `none`.
- Every frontmatter key is present, with an allowed value.
- Not a narrative: no "we tried", no timeline.

## Dedupe decision tree

Before writing, `search` the Trigger tokens and the Fix over the index and `cases/`:

1. Nothing found → new case.
2. Same trigger, same fix → update: `recurrence` +1, `last_seen`, confidence per the table, add the source.
3. Same trigger, different root cause → new case; both Evidence lines get `see <other id>`; rules must differ.
4. Same root cause, another symptom or file type → add one `Variant:` line under the Trigger; no new file.
5. Existing case stale or wrong → new case with `supersedes: <old id>`; old case `status: deprecated`, file and
   index row kept.

## Index row

Catalog: [../templates/index.template.md](../templates/index.template.md). One row per case, newest last:

```text
| <id> | <type> | <area> | <tag1, tag2> | <confidence> | <Rule line verbatim> |
```

A deprecated case's rule cell starts with `deprecated → <id>`. Rewrite the row on every update; keep the file flat.
A case without an index row is invisible to `recall`.

## How `recall` matches

`recall` returns at most 5 cases; stop when 5 hits are collected. `study.py recall` does steps 1–3 and the ranking
(`--diff` adds `git diff --name-only HEAD`); step 4 is the agent's:

1. `tags` — exact token match against the intent text and the given paths.
2. Trigger text — grep case bodies for identifiers, file names and error fragments in the intent or in
   `git diff --name-only`.
3. File types of the given paths mapped to `area`.
4. claude-mem `mem-search` with the same intent when installed; cited as `mem: <one line>`, never written into a case
   without a source ref.

Rank: tag or Trigger hit > file-type match; then confidence, then `last_seen`. An `area`-only match never fills a
slot: `recall: none` beats five generic cases. Deprecated cases are never returned.
