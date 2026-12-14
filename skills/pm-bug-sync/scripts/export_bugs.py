#!/usr/bin/env python3
"""Export howls bug batches (+ joined fix batches) to xlsx, or to JSON rows on stdout.

Reads `.howl/tester/batches/bug-*.md` and `.howl/dev/fixes/fix-*.md` (tables per pm-orchestrate
references/handoff.md). Stdlib only, plus openpyxl for the xlsx output.

  export_bugs.py [--root DIR] [--slug SLUG] [--out FILE]   write the xlsx
  export_bugs.py --json [--root DIR] [--slug SLUG]          print rows as JSON (no openpyxl needed)
  export_bugs.py --from-jira ISSUES.json [--root DIR] [--out FILE] [--batch-out FILE]
      saved Jira search result -> jira-bugs-<date>.xlsx + a new bug batch for keys not in any batch yet
  export_bugs.py --jira-plan STATES.json [--deployed] [--keys K1,K2] [--json] [--root DIR] [--slug SLUG]
      Jira-sourced rows + the issues' current state (read by the agent) -> per-key plan (transition / comment / skip)
  export_bugs.py --sync-log RESULTS.json [--root DIR]
      the --jira-plan --json output with "result"/"reason" filled per action -> append .howl/pm/exports/jira-sync-<date>.md
  export_bugs.py --self-check                               build sample batches in a tempdir and assert
Run with no arguments where no `.howl/` exists → self-check.
Needs howls-lib (batch_table.py). Exit: 0 ok · 1 failure · 2 bad input or howls-lib missing.

STATES.json (built from the channel's reads, references/jira.md § Jira flow step 3):
  {"status_map": {...optional overrides of jira.status_map...},
   "issues": {"ABC-12": {"status": "In Progress", "resolution": null,
                         "transitions": [{"id": "31", "to": "Fixed"}], "latest_comment": "<text or ADF>"}}}
"""
import argparse
import datetime
import json
import os
import re
import shutil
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
    sys.stderr.write("export_bugs.py: howls-lib not found (set HOWLS_LIB=<dir with batch_table.py> or install howls-lib next to this skill)\n")
    sys.exit(2)


sys.path.insert(0, _find_lib())
from batch_table import COLUMNS, NUM, collect  # noqa: E402  (shared bug/fix table parser)

WIDTHS = {"Batch": 9, "Testcase_ID": 12, "Severity": 9, "Title": 32, "Steps": 40, "Expected": 30,
          "Actual": 30, "Evidence": 30, "Status": 10, "Fix status": 10, "Root cause": 36, "Fix files": 30,
          "Regression test": 28, "Source": 14}
SEVERITY = {"blocker": "block", "highest": "block", "critical": "block", "high": "major", "major": "major"}
# heading line: "Expected: x", "*Steps to reproduce:*", "h3. Actual result"
SECTION = re.compile(r"^(?:h\d\.)?[\s*_#]*(steps(?: to reproduce)?|expected(?: results?)?|actual(?: results?)?)"
                     r"(?:[\s*_]*:[\s*_]*(.*)|[\s*_]*)$", re.I)


def adf_text(node):
    """Description as text: v2 is a string, v3 (Cloud) is an ADF tree."""
    if isinstance(node, str) or node is None:
        return node or ""
    if node.get("type") == "text":
        return node.get("text", "")
    sep = "\n" if node.get("type") in ("doc", "bulletList", "orderedList") else ""
    return sep.join(adf_text(c) for c in node.get("content", []))


def split_description(text):
    """Steps / Expected / Actual sections by heading keyword; no heading → all of it is Steps."""
    out, key = {"Steps": [], "Expected": [], "Actual": []}, "Steps"
    for line in text.replace("\r", "").splitlines():
        m = SECTION.match(line.strip())
        if m:
            key = m.group(1).split()[0].capitalize()
            line = m.group(2) or ""
        if line.strip():
            out[key].append(line.strip())
    return {k: "\n".join(v) or "see Jira" for k, v in out.items()}


def jira_rows(issues, batch, known):
    """Jira issues → export rows; `known` maps an already-batched key to its batch."""
    rows = []
    for i in issues:
        f, key = i.get("fields", {}), i["key"]
        base = i.get("self", "").split("/rest/")[0]
        links = [f"{base}/browse/{key}"] + [a.get("content", "") for a in f.get("attachment") or []]
        row = {"Batch": known.get(key, batch), "Testcase_ID": key, "Title": f.get("summary", ""),
               "Severity": SEVERITY.get(((f.get("priority") or {}).get("name") or "").lower(), "minor"),
               "Evidence": "\n".join(l for l in links if l), "Status": "open", "Source": f"jira:{key}",
               "Fix status": "", "Root cause": "", "Fix files": "", "Regression test": ""}
        row.update(split_description(adf_text(f.get("description"))))
        rows.append(row)
    return rows


def write_batch(rows, out, nn):
    cell = lambda v: v.replace("|", "\\|").replace("\n", "<br>")
    head = ["Testcase_ID", "Severity", "Title", "Steps", "Expected", "Actual", "Evidence", "Status", "Source"]
    lines = [f"# Bug batch bug-{nn:02d} — jira", "- feature: jira · build: - · env: test",
             f"- created: {datetime.datetime.now():%Y-%m-%d %H:%M} · tester: pm-bug-sync pull", "",
             "| " + " | ".join(h if h != "Evidence" else "Evidence path" for h in head) + " |",
             "|" + " --- |" * len(head)]
    lines += ["| " + " | ".join(cell(r[h]) for h in head) + " |" for r in rows]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")


def from_jira(root, src, out=None, batch_out=None):
    data = json.loads(Path(src).read_text(encoding="utf-8"))
    issues = data if isinstance(data, list) else data.get("issues", [])
    known = {r["Source"][5:]: r["Batch"] for r in collect(root) if r["Source"].startswith("jira:")}
    nums = [int(NUM.search(f.name).group(1)) for f in (Path(root) / ".howl/tester/batches").glob("bug-*.md")]
    nn = max(nums, default=0) + 1
    rows = jira_rows(issues, f"bug-{nn:02d}", known)
    new = [r for r in rows if r["Testcase_ID"] not in known]
    batch = None
    if new:
        batch = Path(batch_out) if batch_out else Path(root) / f".howl/tester/batches/bug-{nn:02d}.md"
        write_batch(new, batch, nn)
    out = Path(out) if out else Path(root) / f".howl/pm/exports/jira-bugs-{datetime.date.today():%Y-%m-%d}.xlsx"
    write_xlsx(rows, out)
    return out, batch, len(rows), len(new)


DEFAULT_MAP = {"fixed": {"status": "Fixed"}, "wontdo": {"status": "Resolved", "resolution": "Won't Do"},
               "deployed": {"status": "Resolved", "resolution": "Done"}}
RESULTS = ("ok", "skip", "fail")


def _name(v):
    return (v.get("name") if isinstance(v, dict) else v) or ""


def row_state(row, status_map):
    """references/jira.md § Config: wontdo > fixed (fixed/verified or fix fixed) > a status_map key equal to Status."""
    st, fx = row["Status"].lower(), row["Fix status"].lower()
    if "wontdo" in (st, fx):
        return "wontdo"
    if st in ("fixed", "verified") or fx == "fixed":
        return "fixed"
    return st if st in status_map else None


def comment_text(row, state):
    evidence = ", ".join(l for l in row["Evidence"].splitlines() if l.strip()) or "n/a"
    return "\n".join([f"[pm-bug-sync batch {row['Batch']}] {row['Testcase_ID']}: {state}",
                      f"Root cause: {row['Root cause'] or 'n/a'}", f"Fix files: {row['Fix files'] or 'n/a'}",
                      f"Regression test: {row['Regression test'] or 'n/a'}", f"Evidence: {evidence}"])


def jira_plan(root, states_path, slug="all", deployed=False, keys=None):
    """One action per Jira-sourced row: transition | resolution | comment | skip (references/jira.md steps 2-4)."""
    data = json.loads(Path(states_path).read_text(encoding="utf-8"))
    smap = {**DEFAULT_MAP, **{k.lower(): v for k, v in (data.get("status_map") or {}).items()}}
    issues = data.get("issues") or {}
    actions = []
    for r in collect(root, slug):
        if not r["Source"].startswith("jira:"):
            continue
        key = r["Source"][5:]
        if keys and key not in keys:
            continue
        state = row_state(r, smap)
        if deployed:
            state = "deployed" if state == "fixed" else None
        a = {"key": key, "batch": r["Batch"], "testcase_id": r["Testcase_ID"], "state": state, "current": "",
             "target": "", "resolution": None, "transition_id": None, "comment": None, "action": "skip",
             "result": "skip", "reason": ""}
        actions.append(a)
        if state is None:
            a["reason"] = f"state {r['Status'] or 'open'}: no Jira change"
            continue
        a["target"], a["resolution"] = smap[state]["status"], smap[state].get("resolution")
        s = issues.get(key)
        if s is None:
            a["reason"] = "not read"
            continue
        cur, cur_res = _name(s.get("status")), _name(s.get("resolution"))
        a["current"] = cur + (f" ({cur_res})" if cur_res else "")
        marked = f"[pm-bug-sync batch {r['Batch']}] {r['Testcase_ID']}: {state}" in adf_text(s.get("latest_comment"))
        same_status = cur.lower() == a["target"].lower()
        same_res = not a["resolution"] or cur_res.lower() == a["resolution"].lower()
        if same_status and same_res and marked:
            a["reason"] = f"already {a['target']}" + (f" ({a['resolution']})" if a["resolution"] else "")
            continue
        if not same_status:
            t = next((t for t in s.get("transitions") or [] if _name(t.get("to")).lower() == a["target"].lower()), None)
            if t is None:
                a["reason"] = f"no transition to {a['target']} from {cur or '?'}"
                continue
            a["transition_id"] = str(t["id"])
        a["action"] = "transition" if a["transition_id"] else ("resolution" if not same_res else "comment")
        a["comment"] = None if marked else comment_text(r, state)
        a["result"] = None
    return actions


def plan_lines(actions, command, scope):
    out = [f"### Jira plan — {command} · {scope}"]
    for a in actions:
        if a["action"] == "skip":
            out.append(f"- {a['key']} · skip · {a['reason']}")
            continue
        res = f" ({a['resolution']})" if a["resolution"] else ""
        note = (a["comment"] or "no comment (marker present)").splitlines()[0][:60]
        out.append(f"- {a['key']} · {a['current'] or '?'} → {a['target']}{res} · {note}")
    n = {k: sum(a["action"] == k for a in actions) for k in ("transition", "resolution", "comment", "skip")}
    out.append("plan: " + " · ".join(f"{v} {k}" for k, v in n.items()))
    return out


def sync_log(root, results_path):
    """Append one run section to the day's sync log (references/jira.md § Sync log); the old file is kept as .bak."""
    data = json.loads(Path(results_path).read_text(encoding="utf-8"))
    actions = data.get("actions") or []
    bad = [a.get("key", "?") for a in actions if a.get("result") not in RESULTS]
    if bad:
        raise ValueError(f"result must be one of {'|'.join(RESULTS)}: {', '.join(bad)}")
    cell = lambda v: str(v or "").replace("|", "\\|").replace("\n", " ")
    lines = [f"## {datetime.datetime.now():%H:%M} — {data.get('command', 'jira')} · {data.get('scope', 'all')}",
             "| Key | Batch · Testcase_ID | Result | Reason |", "| --- | --- | --- | --- |"]
    lines += [f"| {cell(a['key'])} | {cell(a.get('batch'))} · {cell(a.get('testcase_id'))} | {a['result']} | "
              f"{cell(a.get('reason'))} |" for a in actions]
    out = Path(root) / f".howl/pm/exports/jira-sync-{datetime.date.today():%Y-%m-%d}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    old = ""
    if out.exists():
        shutil.copyfile(out, str(out) + ".bak")
        old = out.read_text(encoding="utf-8").rstrip("\n") + "\n\n"
    out.write_text(old + "\n".join(lines) + "\n", encoding="utf-8")
    n = {k: sum(a["result"] == k for a in actions) for k in RESULTS}
    return out, n


def write_xlsx(rows, out):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font
    from openpyxl.utils import get_column_letter
    wb = Workbook()
    ws = wb.active
    ws.title = "Bugs"
    ws.append(COLUMNS)
    for r in rows:
        ws.append([r[c] for c in COLUMNS])
    for cell in ws[1]:
        cell.font = Font(bold=True)
    wrap = Alignment(wrap_text=True, vertical="top")
    for row in ws.iter_rows():
        for cell in row:
            cell.alignment = wrap
            if cell.data_type == "f":  # bug text is untrusted: "=..." stays text, never a formula
                cell.data_type = "s"
    for i, c in enumerate(COLUMNS, 1):
        ws.column_dimensions[get_column_letter(i)].width = WIDTHS[c]
    ws.freeze_panes = "A2"
    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)


SAMPLE_BUG = """# Bug batch bug-03 — invoice-approval
- feature: invoice-approval · build: abc123 · env: test
- created: 2026-01-01 10:00 · tester: t

| Testcase_ID | Severity | Title | Steps | Expected | Actual | Evidence path | Status | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-001 | block | Approve fails | 1. open<br>2. approve | approved | error 500 | .howl/tester/evidence/a.png | fixed | jira:ABC-12 |
| TC-002 | minor | =HYPERLINK("http://x","y") | 1. open | "Approve" | "Aprove" | .howl/tester/evidence/b.png | open | - |
"""
SAMPLE_OLD = """# Bug batch bug-01 — login
- feature: login · build: x · env: local

| Testcase_ID | Severity | Title | Steps | Expected | Actual | Evidence path | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TC-001 | major | Old bug | 1. a | b | c | .howl/tester/evidence/c.png | verified |
"""
SAMPLE_FIX = """---
answers: bug-03
---
# Fix batch fix-03
- branch: b · commit: c · created: 2026-01-01 11:00

| Testcase_ID | Root cause | Fix (files) | Regression unit test | Status |
| --- | --- | --- | --- | --- |
| TC-001 | null approver | `src/a.x`, `src/b.x` | `test_approve` | fixed |
| TC-002 | not a bug: wording matches the SRS | - | - | wontdo |
"""
SAMPLE_JIRA = {"issues": [
    {"key": "ABC-20", "self": "https://jira.test/rest/api/2/issue/1", "fields": {
        "summary": "Save fails", "priority": {"name": "Blocker"},
        "description": "*Steps to reproduce:*\r\n1. open\r\n2. save\r\nExpected: hash\r\nSteps are kept\r\nh3. Actual result\r\na | b",
        "attachment": [{"content": "https://jira.test/a.png"}]}},
    {"key": "ABC-21", "self": "https://jira.test/rest/api/2/issue/2", "fields": {
        "summary": "Typo", "priority": {"name": "Low"},
        "description": {"type": "doc", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "plain text"}]}]}}},
    {"key": "ABC-12", "self": "https://jira.test/rest/api/2/issue/3", "fields": {"summary": "Known", "description": None}},
]}


def self_check():
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        (root / ".howl/tester/batches").mkdir(parents=True)
        (root / ".howl/dev/fixes").mkdir(parents=True)
        (root / ".howl/tester/batches/bug-03.md").write_text(SAMPLE_BUG, encoding="utf-8")
        (root / ".howl/tester/batches/bug-01.md").write_text(SAMPLE_OLD, encoding="utf-8")
        (root / ".howl/dev/fixes/fix-03.md").write_text(SAMPLE_FIX, encoding="utf-8")

        rows = collect(root)
        assert len(rows) == 3, rows
        old = [r for r in rows if r["Batch"] == "bug-01"][0]
        assert old["Root cause"] == "" and old["Source"] == "-", old  # same TC id, other batch: no join
        rows = collect(root, "invoice-approval")
        assert [r["Testcase_ID"] for r in rows] == ["TC-001", "TC-002"], rows
        tc1, tc2 = rows
        assert tc1["Root cause"] == "null approver" and tc1["Regression test"] == "`test_approve`", tc1
        assert tc1["Steps"] == "1. open\n2. approve" and tc1["Source"] == "jira:ABC-12", tc1
        assert tc1["Evidence"] == ".howl/tester/evidence/a.png" and tc1["Fix status"] == "fixed", tc1
        assert tc2["Fix status"] == "wontdo" and tc2["Root cause"].startswith("not a bug"), tc2
        assert tc2["Source"] == "-", tc2

        out = root / "out.xlsx"
        write_xlsx(rows, out)
        from openpyxl import load_workbook
        ws = load_workbook(out).active
        assert ws.max_row == 3 and ws.max_column == len(COLUMNS), (ws.max_row, ws.max_column)
        assert [c.value for c in ws[1]] == COLUMNS and ws["A1"].font.bold and ws.freeze_panes == "A2"
        assert ws.cell(2, COLUMNS.index("Steps") + 1).value == "1. open\n2. approve"
        title = ws.cell(3, COLUMNS.index("Title") + 1)
        assert title.data_type == "s" and title.value.startswith("=HYPERLINK"), (title.data_type, title.value)

        src = root / "issues.json"
        src.write_text(json.dumps(SAMPLE_JIRA), encoding="utf-8")
        xlsx, batch, n, new = from_jira(root, src)
        assert (n, new) == (3, 2) and batch.name == "bug-04.md", (n, new, batch)
        jrows = [r for r in collect(root) if r["Batch"] == "bug-04"]
        assert [r["Testcase_ID"] for r in jrows] == ["ABC-20", "ABC-21"], jrows
        j20, j21 = jrows
        assert j20["Severity"] == "block" and j20["Status"] == "open" and j20["Source"] == "jira:ABC-20", j20
        assert j20["Steps"] == "1. open\n2. save" and j20["Expected"] == "hash\nSteps are kept" and j20["Actual"] == "a | b", j20
        assert j20["Evidence"] == "https://jira.test/browse/ABC-20\nhttps://jira.test/a.png", j20
        assert j21["Severity"] == "minor" and j21["Steps"] == "plain text" and j21["Expected"] == "see Jira", j21
        assert load_workbook(xlsx).active.max_row == 4
        assert from_jira(root, src)[1:] == (None, 3, 0)  # re-pull: every key batched, no new batch

        states = root / "states.json"
        states.write_text(json.dumps({"issues": {
            "ABC-12": {"status": {"name": "In Progress"}, "resolution": None, "latest_comment": "older note",
                       "transitions": [{"id": 21, "to": {"name": "Done"}}, {"id": 31, "to": "fixed"}]},
            "ABC-20": {"status": "Open", "transitions": []}}}), encoding="utf-8")
        plan = {a["key"]: a for a in jira_plan(root, states)}
        p12 = plan["ABC-12"]
        assert (p12["action"], p12["transition_id"], p12["target"], p12["result"]) == ("transition", "31", "Fixed", None), p12
        assert p12["comment"].splitlines()[0] == "[pm-bug-sync batch bug-03] TC-001: fixed", p12["comment"]
        assert "Fix files: `src/a.x`, `src/b.x`" in p12["comment"] and "Evidence: .howl/tester/evidence/a.png" in p12["comment"]
        assert plan["ABC-20"]["reason"] == "state open: no Jira change" and plan["ABC-21"]["result"] == "skip"
        lines = plan_lines(list(plan.values()), "jira", "all")
        assert lines[1] == "- ABC-12 · In Progress → Fixed · [pm-bug-sync batch bug-03] TC-001: fixed", lines
        assert lines[-1] == "plan: 1 transition · 0 resolution · 0 comment · 2 skip", lines
        marker = p12["comment"]
        states.write_text(json.dumps({"issues": {"ABC-12": {"status": "Fixed", "latest_comment": marker}}}), encoding="utf-8")
        assert jira_plan(root, states)[0]["reason"] == "already Fixed"  # idempotent: at target + marker
        states.write_text(json.dumps({"issues": {"ABC-12": {"status": "Fixed", "latest_comment": "x", "transitions": [
            {"id": "51", "to": {"name": "Resolved"}}]}}}), encoding="utf-8")
        d = jira_plan(root, states, deployed=True, keys={"ABC-12"})
        assert len(d) == 1 and (d[0]["state"], d[0]["transition_id"], d[0]["resolution"]) == ("deployed", "51", "Done"), d
        states.write_text(json.dumps({"issues": {"ABC-12": {"status": "Resolved", "resolution": {"name": "Fixed"}}}}), encoding="utf-8")
        d = jira_plan(root, states, deployed=True)
        assert (d[0]["action"], d[0]["transition_id"]) == ("resolution", None), d  # right status, wrong resolution

        res = root / "results.json"
        acts = [dict(a, result=a["result"] or "ok", reason=a["reason"] or "In Progress → Fixed, commented") for a in plan.values()]
        res.write_text(json.dumps({"command": "jira", "scope": "all", "actions": acts}), encoding="utf-8")
        log, n = sync_log(root, res)
        sync_log(root, res)
        text = log.read_text(encoding="utf-8")
        assert n == {"ok": 1, "skip": 2, "fail": 0} and text.count("| --- | --- | --- | --- |") == 2, (n, text)
        assert "| ABC-12 | bug-03 · TC-001 | ok | In Progress → Fixed, commented |" in text, text
        assert Path(str(log) + ".bak").read_text(encoding="utf-8").count("## ") == 1
        res.write_text(json.dumps({"actions": [dict(acts[0], result="done")]}), encoding="utf-8")
        try:
            sync_log(root, res)
            raise AssertionError("bad result accepted")
        except ValueError:
            pass
    print("self-check: ok (3 rows, 14 columns, fix join by batch + Testcase_ID; jira pull 2 new, 1 known, re-pull no-op; "
          "jira plan transition/resolution/skip + idempotent; sync log append + .bak)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=".", help="project root containing .howl/ (default: .)")
    ap.add_argument("--slug", default="all", help="feature slug, or all (default)")
    ap.add_argument("--out", help="xlsx path (default: <root>/.howl/pm/exports/bugs-<yyyy-mm-dd>.xlsx)")
    ap.add_argument("--json", action="store_true", help="print rows as JSON to stdout, write no file")
    ap.add_argument("--from-jira", metavar="ISSUES_JSON", help="saved Jira search JSON → xlsx + new bug batch")
    ap.add_argument("--batch-out", help="bug batch path for --from-jira (default: next .howl/tester/batches/bug-NN.md)")
    ap.add_argument("--jira-plan", metavar="STATES_JSON", help="issues' current Jira state → per-key plan (read-only)")
    ap.add_argument("--deployed", action="store_true", help="with --jira-plan: the `jira deployed` command")
    ap.add_argument("--keys", help="with --jira-plan: comma-separated Jira keys (default: all)")
    ap.add_argument("--sync-log", metavar="RESULTS_JSON", help="plan JSON with result/reason filled → append the sync log")
    ap.add_argument("--self-check", action="store_true", help="run the built-in check and exit")
    args = ap.parse_args()
    root = Path(args.root)
    if args.self_check or (len(sys.argv) == 1 and not (root / ".howl").is_dir()):
        return self_check()
    try:
        if args.jira_plan:
            keys = set(k.strip() for k in args.keys.split(",") if k.strip()) if args.keys else None
            command = "jira deployed" if args.deployed else "jira"
            scope = ",".join(sorted(keys)) if keys else args.slug
            actions = jira_plan(root, args.jira_plan, args.slug, args.deployed, keys)
            if not actions:
                print("jira: no Jira-sourced bugs")
                return
            lines = plan_lines(actions, command, scope)
            if args.json:
                json.dump({"command": command, "scope": scope, "actions": actions}, sys.stdout, ensure_ascii=False, indent=1)
                print()
                sys.stderr.write(lines[-1] + "\n")
            else:
                print("\n".join(lines))
            return
        if args.sync_log:
            out, n = sync_log(root, args.sync_log)
            print(f"{out} · " + " · ".join(f"{k} {v}" for k, v in n.items()))
            return 1 if n["fail"] else 0
    except (OSError, ValueError, KeyError) as e:  # json.JSONDecodeError is a ValueError
        sys.stderr.write(f"export_bugs.py: {e}\n")
        return 2
    if args.from_jira:
        out, batch, n, new = from_jira(root, args.from_jira, args.out, args.batch_out)
        print(f"{out} · {n} issues · batch: {batch or 'none'} · new {new} · skipped {n - new}")
        return
    rows = collect(root, args.slug)
    if args.json:
        json.dump(rows, sys.stdout, ensure_ascii=False, indent=1)
        print()
        return
    out = Path(args.out) if args.out else root / f".howl/pm/exports/bugs-{datetime.date.today():%Y-%m-%d}.xlsx"
    write_xlsx(rows, out)
    print(f"{out} · {len(rows)} rows")


if __name__ == "__main__":
    sys.exit(main())
