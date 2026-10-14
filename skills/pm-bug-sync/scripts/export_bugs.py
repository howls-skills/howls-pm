#!/usr/bin/env python3
"""Export howls bug batches (+ joined fix batches) to xlsx, or to JSON rows on stdout.

Reads `.howl/tester/batches/bug-*.md` and `.howl/dev/fixes/fix-*.md` (tables per pm-orchestrate
references/handoff.md). Stdlib only, plus openpyxl for the xlsx output.

  export_bugs.py [--root DIR] [--slug SLUG] [--out FILE]   write the xlsx
  export_bugs.py --json [--root DIR] [--slug SLUG]          print rows as JSON (no openpyxl needed)
  export_bugs.py --from-jira ISSUES.json [--root DIR] [--out FILE] [--batch-out FILE]
      saved Jira search result -> jira-bugs-<date>.xlsx + a new bug batch for keys not in any batch yet
  export_bugs.py --self-check                               build sample batches in a tempdir and assert
Run with no arguments where no `.howl/` exists → self-check.
"""
import argparse
import datetime
import json
import re
import sys
import tempfile
from pathlib import Path

COLUMNS = ["Batch", "Testcase_ID", "Severity", "Title", "Steps", "Expected", "Actual", "Evidence",
           "Status", "Fix status", "Root cause", "Fix files", "Regression test", "Source"]
WIDTHS = {"Batch": 9, "Testcase_ID": 12, "Severity": 9, "Title": 32, "Steps": 40, "Expected": 30,
          "Actual": 30, "Evidence": 30, "Status": 10, "Fix status": 10, "Root cause": 36, "Fix files": 30,
          "Regression test": 28, "Source": 14}
# bug/fix table header -> export column
BUG_HEADERS = {"testcase_id": "Testcase_ID", "severity": "Severity", "title": "Title", "steps": "Steps",
               "expected": "Expected", "actual": "Actual", "evidence path": "Evidence", "evidence": "Evidence",
               "status": "Status", "source": "Source"}
FIX_HEADERS = {"testcase_id": "Testcase_ID", "root cause": "Root cause", "fix (files)": "Fix files",
               "fix files": "Fix files", "regression unit test": "Regression test",
               "regression test": "Regression test", "status": "Fix status"}
NUM = re.compile(r"(?:bug|fix)-(\d+)")


def cells(line):
    parts = re.split(r"(?<!\\)\|", line.strip().strip("|"))
    return [re.sub(r"<br\s*/?>", "\n", p.strip().replace("\\|", "|"), flags=re.I) for p in parts]


def parse_table(text, header_map):
    """First markdown table whose header contains Testcase_ID → list of dicts keyed by export column."""
    rows, keys = [], None
    for line in text.splitlines():
        if not line.lstrip().startswith("|"):
            if keys:
                break
            continue
        row = cells(line)
        if keys is None:
            if any(c.lower() == "testcase_id" for c in row):
                keys = [header_map.get(c.lower()) for c in row]
            continue
        if all(set(c) <= set("-: ") for c in row):
            continue
        rows.append({k: v for k, v in zip(keys, row) if k})
    return rows


def batch_slugs(text):
    slugs = set()
    m = re.search(r"^#\s*Bug batch\s+bug-\d+\s*[—-]+\s*(\S+)", text, re.M)
    if m:
        slugs.add(m.group(1))
    m = re.search(r"feature:\s*([^\s·]+)", text)
    if m:
        slugs.add(m.group(1))
    return slugs


def collect(root, slug=None):
    root = Path(root)
    fixes = {}
    for f in sorted((root / ".howl/dev/fixes").glob("fix-*.md")):
        nn = int(NUM.search(f.name).group(1))
        for r in parse_table(f.read_text(encoding="utf-8"), FIX_HEADERS):
            fixes[(nn, r.get("Testcase_ID", ""))] = r  # later rounds append rows: last wins
    out = []
    for f in sorted((root / ".howl/tester/batches").glob("bug-*.md")):
        text = f.read_text(encoding="utf-8")
        if slug and slug != "all" and slug not in batch_slugs(text):
            continue
        nn = int(NUM.search(f.name).group(1))
        for r in parse_table(text, BUG_HEADERS):
            fix = fixes.get((nn, r.get("Testcase_ID", "")), {})
            row = {c: r.get(c) or fix.get(c) or "" for c in COLUMNS}
            row["Batch"] = f"bug-{nn:02d}"
            row["Source"] = row["Source"] or "-"
            out.append(row)
    return out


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
    print("self-check: ok (3 rows, 14 columns, fix join by batch + Testcase_ID; jira pull 2 new, 1 known, re-pull no-op)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=".", help="project root containing .howl/ (default: .)")
    ap.add_argument("--slug", default="all", help="feature slug, or all (default)")
    ap.add_argument("--out", help="xlsx path (default: <root>/.howl/pm/exports/bugs-<yyyy-mm-dd>.xlsx)")
    ap.add_argument("--json", action="store_true", help="print rows as JSON to stdout, write no file")
    ap.add_argument("--from-jira", metavar="ISSUES_JSON", help="saved Jira search JSON → xlsx + new bug batch")
    ap.add_argument("--batch-out", help="bug batch path for --from-jira (default: next .howl/tester/batches/bug-NN.md)")
    ap.add_argument("--self-check", action="store_true", help="run the built-in check and exit")
    args = ap.parse_args()
    root = Path(args.root)
    if args.self_check or (len(sys.argv) == 1 and not (root / ".howl").is_dir()):
        return self_check()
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
    main()
