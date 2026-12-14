#!/usr/bin/env python3
"""PM checks before forwarding a bug or fix batch (pm-orchestrate references/handoff.md § PM checks).

  check_batch.py bug-NN [fix-NN] [--root DIR]   names under .howl/tester/batches/ and .howl/dev/fixes/, or file paths
  check_batch.py --self-check

Bug batch: every row has a unique Testcase_ID, a severity block|major|minor, a known Status and an evidence path
that exists (http links are accepted as is). Fix batch: `answers:` names the bug batch, every row is in the bug batch,
Status is fixed|wontdo, a fixed row names a regression test found in the repo (file path or name via git grep),
a wontdo row states its reason. Not checked here (judgment): Testcase_IDs against the tester's cases, a row that is
really an SRS question, the unit suite being green. Read-only. Needs howls-lib (batch_table.py).
Prints one line per problem, then `check_batch: …`. Exit 0 clean · 1 problems · 2 bad arguments or missing file.
"""
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path


def _find_lib():
    """howls-lib/scripts: $HOWLS_LIB → <skills dir>/howls-lib/scripts (path as called, then realpath) → ~/.agents → ~/.claude."""
    here = Path(__file__)
    cands = [os.environ.get("HOWLS_LIB", "")] + [str(p.parents[2] / "howls-lib/scripts") for p in (here.absolute(), here.resolve())]
    cands += [str(Path.home() / f"{d}/skills/howls-lib/scripts") for d in (".agents", ".claude")]
    for c in cands:
        if c and (Path(c) / "batch_table.py").is_file():
            return c
    sys.stderr.write("check_batch.py: howls-lib not found (set HOWLS_LIB=<dir with batch_table.py> or install howls-lib next to this skill)\n")
    sys.exit(2)


sys.path.insert(0, _find_lib())
from batch_table import BUG_HEADERS, FIX_HEADERS, parse_table  # noqa: E402

SEVERITIES = {"block", "major", "minor"}
BUG_STATUS = {"open", "fixed", "verified", "reopened", "wontdo"}
FIX_STATUS = {"fixed", "wontdo"}
EMPTY = {"", "-", "n/a"}


def resolve(root, arg, folder):
    p = Path(arg)
    if not p.is_file():
        p = Path(root) / folder / (arg if arg.endswith(".md") else arg + ".md")
    if not p.is_file():
        sys.stderr.write(f"check_batch.py: no such batch: {arg} ({p})\n")
        sys.exit(2)
    return p


def found_in_repo(root, name):
    """`file::name` → the file exists and holds the name; a bare file → it exists; a bare name → git grep (else grep -r)."""
    parts = [s.strip() for s in re.split(r"::| > |#", name) if s.strip()] or [name]
    files = [Path(root) / s for s in parts if (Path(root) / s).is_file()]
    names = [s for s in parts if Path(root) / s not in files]
    if files:
        return not names or any(names[-1] in f.read_text(encoding="utf-8", errors="ignore") for f in files)
    r = subprocess.run(["git", "-C", str(root), "grep", "-qF", "--", names[-1], ":(exclude).howl"], capture_output=True)
    if r.returncode == 128:  # not a git repo
        r = subprocess.run(["grep", "-rqF", "--exclude-dir=.git", "--exclude-dir=.howl", "--exclude-dir=node_modules",
                            "--", names[-1], str(root)], capture_output=True)
    return r.returncode == 0


def check(root, bug_arg, fix_arg=None):
    root = Path(root)
    problems = []
    bug = resolve(root, bug_arg, ".howl/tester/batches")
    rows = parse_table(bug.read_text(encoding="utf-8"), BUG_HEADERS)
    if not rows:
        problems.append(f"{bug.stem} · no table with a Testcase_ID column")
    seen = set()
    for r in rows:
        tc = r.get("Testcase_ID", "")
        say = lambda m: problems.append(f"{bug.stem} · {tc or '?'} · {m}")
        if tc in EMPTY:
            say("no Testcase_ID")
        elif tc in seen:
            say("duplicate Testcase_ID")
        seen.add(tc)
        if r.get("Severity", "").lower() not in SEVERITIES:
            say(f"severity {r.get('Severity', '')!r} not block|major|minor")
        if r.get("Status", "").lower() not in BUG_STATUS:
            say(f"status {r.get('Status', '')!r} not {'|'.join(sorted(BUG_STATUS))}")
        ev = [e.strip() for e in re.split(r"\n|,\s+", r.get("Evidence", "")) if e.strip() not in EMPTY]
        if not ev:
            say("no evidence path")
        for e in ev:
            if not e.startswith(("http://", "https://")) and not (root / e.strip("`")).exists():
                say(f"evidence missing: {e}")
    fix_rows = []
    if fix_arg:
        fix = resolve(root, fix_arg, ".howl/dev/fixes")
        text = fix.read_text(encoding="utf-8")
        m = re.search(r"^answers:\s*(\S+)", text, re.M)
        if not m or m.group(1) != bug.stem:
            problems.append(f"{fix.stem} · answers: {m.group(1) if m else 'missing'}, expected {bug.stem}")
        fix_rows = parse_table(text, FIX_HEADERS)
        for r in fix_rows:
            tc = r.get("Testcase_ID", "")
            say = lambda msg: problems.append(f"{fix.stem} · {tc or '?'} · {msg}")
            st = r.get("Fix status", "").lower()
            if tc not in seen:
                say(f"not in {bug.stem}")
            if st not in FIX_STATUS:
                say(f"status {r.get('Fix status', '')!r} not fixed|wontdo")
            elif st == "fixed":
                tests = re.findall(r"`([^`]+)`", r.get("Regression test", "")) or [r.get("Regression test", "").strip()]
                tests = [t for t in tests if t not in EMPTY]
                if not tests:
                    say("fixed without a regression test")
                for t in tests:
                    if not found_in_repo(root, t):
                        say(f"regression test not found: {t}")
            elif r.get("Root cause", "").strip() in EMPTY:
                say("wontdo without a reason in Root cause")
    summary = f"check_batch: {bug.stem} {len(rows)} rows" + (f" · {Path(fix_arg).stem} {len(fix_rows)} rows" if fix_arg else "")
    return problems, summary + f" · problems {len(problems)}"


BUG = """# Bug batch bug-03 — invoice
| Testcase_ID | Severity | Title | Steps | Expected | Actual | Evidence path | Status | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-001 | block | a | 1. x | y | z | ev/a.png, ev/b.png | open | - |
| TC-002 | minor | b | 1. x | y | z | https://jira.test/browse/ABC-1<br>ev/b.png | open | jira:ABC-1 |
"""
FIX = """---
answers: bug-03
---
# Fix batch fix-03
| Testcase_ID | Root cause | Fix (files) | Regression unit test | Status |
| --- | --- | --- | --- | --- |
| TC-001 | null approver | `src/a.py` | `tests/test_a.py::test_approve` | fixed |
| TC-002 | not a bug: wording matches the SRS | - | - | wontdo |
"""
BAD_BUG = BUG.replace("| block |", "| high |").replace("<br>ev/b.png", "<br>ev/missing.png").replace("TC-002", "TC-001")
BAD_FIX = FIX.replace("bug-03", "bug-09").replace("test_approve", "test_nowhere").replace(
    "not a bug: wording matches the SRS", "-") + "| TC-404 | x | - | - | fixed |\n"


def self_check():
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        for rel, text in {".howl/tester/batches/bug-03.md": BUG, ".howl/dev/fixes/fix-03.md": FIX,
                          ".howl/tester/batches/bug-04.md": BAD_BUG, ".howl/dev/fixes/fix-04.md": BAD_FIX,
                          "ev/a.png": "", "ev/b.png": "", "tests/test_a.py": "def test_approve():\n    pass\n"}.items():
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(text, encoding="utf-8")
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        subprocess.run(["git", "-C", str(root), "add", "tests"], check=True)
        problems, summary = check(root, "bug-03", "fix-03")
        assert problems == [] and summary == "check_batch: bug-03 2 rows · fix-03 2 rows · problems 0", (problems, summary)
        assert found_in_repo(root, "test_approve") and not found_in_repo(root, "test_nowhere")
        problems, _ = check(root, "bug-04", "fix-04")
        want = ["bug-04 · TC-001 · severity 'high' not block|major|minor", "bug-04 · TC-001 · duplicate Testcase_ID",
                "bug-04 · TC-001 · evidence missing: ev/missing.png", "fix-04 · answers: bug-09, expected bug-04",
                "fix-04 · TC-001 · regression test not found: tests/test_a.py::test_nowhere",
                "fix-04 · TC-002 · not in bug-04", "fix-04 · TC-002 · wontdo without a reason in Root cause",
                "fix-04 · TC-404 · not in bug-04", "fix-04 · TC-404 · fixed without a regression test"]
        assert problems == want, problems
    print("self-check: ok (clean pair 0 problems; bad pair 9 problems: severity, duplicate, evidence, answers, test, "
          "unknown row, wontdo reason, missing test)")


def main(argv):
    if argv[:1] == ["--self-check"]:
        return self_check()
    root, args = ".", []
    it = iter(argv)
    for a in it:
        if a == "--root":
            root = next(it, ".")
        elif a.startswith("-"):
            sys.stderr.write(__doc__)
            return 2
        else:
            args.append(a)
    if not 1 <= len(args) <= 2:
        sys.stderr.write(__doc__)
        return 2
    problems, summary = check(root, *args)
    print("\n".join(problems + [summary]))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
