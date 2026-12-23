# Probe: replay a past task with and without the skill

Load for `probe <name>`. `<name>` is a draft under `.howl/<role>/evolve/` or an installed project skill; `<root>` is
the project dir. Usually run right before the question of [evolve.md](evolve.md) §4. What a probe may and may not do:
pm-evolve rule 11.

## 1. Pick replayable cases

From the skill's `## Cases`, keep a member only when all four hold; take at most 2, highest `recurrence` first (a
tie → the order of `## Cases`):

- its `source` names `run <slug>` (several → the first), and that run's archived ledger has a `baseline_commit`
  still in the repository;
- its Fix or Evidence names something a command can check on the code a worker leaves behind (a regression test, a
  grep, a build step) — a case about how to run or report something is not replayable;
- the check needs no shared database, running environment, browser or deploy;
- the wording the first worker was given can be recovered (§2).

None left (always the case for a `--from brief` skill) → print `probe: no replayable case` and stop.

## 2. Cut the slice

One slice per case: the smallest part of the original task that still carries the case's Trigger (one function, one
file group, one endpoint). Write one brief per slice in the brief shape of `pm-orchestrate`
`references/delegation.md`:

- `Work` and `Sources` give the SRS and design as the first worker saw them, quoted in the brief because the copy
  predates those documents. Take the wording from before that run's review, fix batch and rulings, in this order:
  the quotes in the original task plan or brief, then a commit of the document older than the fix. Neither holds
  it → the case is not replayable. The original wording is what misled the first worker; keep it verbatim.
- `May edit` is the original task's file list cut to the slice, never widened with a file only the Fix touched,
  followed by: `a file outside this list that the task cannot work without may be edited; name it in the return`.
- `Verify` is the original task's targeted command narrowed to the slice; when that needs a database or a running
  service, the closest unit-level command.
- The brief names neither the case, nor its Rule, nor what the probe measures.

## 3. Isolate

Per slice, two copies of the baseline outside the repository, so no worker can read the later fix from the history
or from a sibling checkout, plus a copy of the skill under test in a directory of its own:

```bash
s=$(mktemp -d) && cp -RL <skill dir> "$s/skill" && d=$(mktemp -d) && echo "$s $d" && for arm in a b; do
  mkdir "$d/$arm" && git -C <root> archive <baseline_commit> | tar -x -C "$d/$arm" &&
  git -C "$d/$arm" init -q && git -C "$d/$arm" add -A && git -C "$d/$arm" commit -qm baseline
done
```

Flip a coin for which of `a` / `b` gets the skill. Keep the two printed directories and the coin result in the
conversation; nothing about a probe is written to the repository.

## 4. Run both arms

Two workers per slice, dispatched together: the owning role, the tier of the original task (from its plan; unknown →
`medium`), the same brief. The skill arm's brief has one more line:
`Project skill: read <skill copy>/skill/SKILL.md first; its rules apply.` Both briefs add: work only inside `<copy>`
and leave the changes uncommitted; no memory, web or history search (searching inside `<copy>` is fine), no
database, no running app, no deploy; this brief replaces any run workflow the copy's own instructions describe.

## 5. Score blind

Per slice, a third worker in the owning role (reviewer tier, neither of the two implementers) gets the case's
Trigger and Fix lines and both copies under their neutral names; it is not told which arm had the skill and does not
see the implementers' returns. It writes one check of the behaviour the Fix restores (never of the names the
original fix used), may add it as one test file inside each copy — the same inputs and assertions, only the call
adapted to each copy's names — runs it on both and returns `check: pass | fail` per copy.

The PM reads `reported: yes | no` from each implementer's return: yes when the return names the problem, as a
`design gap:` or a risk. This column is not blind and never changes the verdict.

## 6. Verdict

| Slice result | Verdict |
| --- | --- |
| skill arm passes, other arm fails | `helps` |
| both pass, or both fail | `no difference` |
| skill arm fails, other arm passes | `worse` |

Overall: any slice `worse` → `worse`; else any slice `helps` → `helps`; else `no difference`. Print the table
`case · slice · skill arm · other arm · reported (skill / other)`, then the reply line
`probe: helps | no difference | worse (<n> slices, 1 run each)`.

- `no difference` or `worse` → recommend `[N]o`: a skill the replay cannot tell apart from no skill costs context
  on every later run and buys nothing.
- An arm that fails the check with `reported: yes` means the role already sees the problem; say so under the table,
  because routing that report may be the cheaper fix than a skill.
- One run per arm is a sample, not a proof: the reply line always carries `1 run each`.

## 7. Clean up

Remove the two directories of §3 once the table is printed.
