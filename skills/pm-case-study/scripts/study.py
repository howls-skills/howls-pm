#!/usr/bin/env python3
"""pm-case-study helpers over .howl/pm/study/ (index.md + cases/<id>.md), per references/case-rules.md.

  study.py recall <intent...> [--paths P...] [--diff]   ≤5 cases: tag or Trigger hit, ranked; "recall: none" otherwise
  study.py search <query...>                            ≤10 cases matched over the index and case bodies
  study.py lint                                         frontmatter, body, quality gate, index parity (exit 1 on errors)
  study.py promote <id> [--apply]                       Rule line → "## Known pitfalls" of the AGENTS.md howl:context
                                                        block (fallback: "## Pitfalls" of CLAUDE.md); case → promoted
  study.py --self-check                                 run against fixtures in a temp dir
Common: --root DIR (default: git toplevel of the cwd). recall --diff adds "git diff --name-only HEAD" to the paths.
Read-only except "promote --apply". promote needs node + howls-lib splice-marker.mjs (lookup: HOWLS_LIB, then
<skills dir>/howls-lib/scripts, ~/.agents/skills/howls-lib/scripts, ~/.claude/skills/howls-lib/scripts).
Exit 0 ok · 1 lint errors / promote refused / unbalanced markers · 2 bad args or missing howls-lib.
"""
import argparse
import contextlib
import difflib
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL = Path(os.path.realpath(__file__)).parent.parent
KEYS = ["id", "type", "area", "stack", "scope", "tags", "confidence", "recurrence", "first_seen", "last_seen",
        "source", "status", "supersedes"]
ALLOWED = {
    "type": {"bug", "gotcha", "lesson", "pattern", "decision"},
    "area": {"backend", "frontend", "ui", "api", "db", "build", "infra", "test", "process"},
    "scope": {"project", "stack"},
    "confidence": {"0.3", "0.7"},
    "status": {"open", "resolved", "promoted", "evolved", "deprecated"},
}
# source kinds of case-rules.md, plus the ones pm-evolve appends (skill, upstream, import)
SOURCES = ("srs", "plan", "commit", "finding", "run", "case", "user", "skill", "upstream", "import")
FIELDS = ["Trigger", "Root cause", "Fix", "Sweep", "Rule", "Evidence"]
EXT_AREA = {".sql": "db", ".prisma": "db", ".tsx": "frontend", ".jsx": "frontend", ".vue": "frontend",
            ".css": "ui", ".scss": "ui", ".html": "ui", ".ts": "backend", ".js": "backend", ".mjs": "backend",
            ".py": "backend", ".java": "backend", ".go": "backend", ".kt": "backend", ".cs": "backend",
            ".yml": "build", ".yaml": "build", ".sh": "infra", ".tf": "infra", ".md": "process"}
SECRET = re.compile(r"https?://|\b\d{1,3}(?:\.\d{1,3}){3}\b|\b(?:password|passwd|secret|token)\s*[=:]\s*\S"
                    r"|BEGIN [A-Z ]*PRIVATE KEY|\b[\w.+-]+@[\w-]+\.[a-z]{2,}\b", re.I)
NARRATIVE = re.compile(r"\b(?:we tried|then we|first we|yesterday|last week)\b|chúng tôi đã thử|hôm qua", re.I)
IDENT = re.compile(r"[\w.:/$@-]*(?:[_./:$@]|\d|[a-z][A-Z])[\w.:/$@-]*")


def die(msg, code=2):
    print(f"study: {msg}", file=sys.stderr)
    sys.exit(code)


def howls_lib(script):
    env = os.environ.get("HOWLS_LIB")
    cands = [Path(env)] if env else [SKILL.parent / "howls-lib/scripts",
                                     Path.home() / ".agents/skills/howls-lib/scripts",
                                     Path.home() / ".claude/skills/howls-lib/scripts"]
    for d in cands:
        if (d / script).is_file():
            return d / script
    die(f"howls-lib {script} not found in {', '.join(map(str, cands))}; install howls-lib or set HOWLS_LIB")


# ---------- parsing ----------

def parse_list(v):
    v = v.strip()
    if v.startswith("[") and v.endswith("]"):
        return [x.strip() for x in v[1:-1].split(",") if x.strip()]
    return [v] if v else []


def read_case(path):
    """→ dict: meta (str values; tags/source lists), fields {Trigger: text…}, lines, text."""
    text = path.read_text(encoding="utf-8")
    lines = text.rstrip("\n").split("\n")
    meta, fields, body_at = {}, {}, 0
    if lines and lines[0] == "---" and "---" in lines[1:]:
        end = lines.index("---", 1)
        key = None
        for line in lines[1:end]:
            m = re.match(r"^([a-z_]+):\s*(.*)$", line)
            if m:
                key, meta[key] = m.group(1), m.group(2).strip()
            elif key and re.match(r"^\s+-\s", line):          # block list
                meta[key] = (meta[key] + ", " if meta[key] else "") + line.strip()[2:]
        for k in ("tags", "source"):
            if k in meta and not meta[k].startswith("["):
                meta[k] = f"[{meta[k]}]"
        body_at = end + 1
    cur = None
    for line in lines[body_at:]:
        m = re.match(r"^\*\*([A-Za-z ]+)\*\*:\s*(.*)$", line)
        if m:
            cur = m.group(1)
            fields[cur] = m.group(2)
        elif cur:
            fields[cur] += "\n" + line
    return {"meta": meta, "fields": fields, "lines": lines, "text": text, "path": path}


def cells(line):
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def read_index(study):
    """→ list of row dicts (id, type, area, tags, confidence, rule, line)."""
    p = study / "index.md"
    if not p.is_file():
        return []
    rows = []
    for n, line in enumerate(p.read_text(encoding="utf-8").split("\n"), 1):
        if not line.startswith("|"):
            continue
        c = cells(line)
        if len(c) < 6 or c[0] == "id" or set(c[0]) <= set("-: "):
            continue
        rows.append({"id": c[0], "type": c[1], "area": c[2], "tags": [t.strip() for t in c[3].split(",") if t.strip()],
                     "confidence": c[4], "rule": "|".join(c[5:]), "line": n})
    return rows


def load(study):
    cases = {}
    for p in sorted((study / "cases").glob("*.md")):
        cases[p.stem] = read_case(p)
    return cases


# ---------- recall / search ----------

def has_token(hay, tok):
    return re.search(r"(?<![\w])" + re.escape(tok) + r"(?![\w])", hay) is not None


def recall(study, intent, paths):
    hay = (intent + " " + " ".join(paths)).lower()
    idents = {t.lower().strip(".:/-") for t in IDENT.findall(intent) if len(t) >= 4}
    idents |= {q.lower() for q in re.findall(r"[`\"']([^`\"']{3,})[`\"']", intent)}
    for p in paths:
        idents |= {Path(p).name.lower(), Path(p).stem.lower()}
    idents.discard("")
    areas = {EXT_AREA.get(Path(p).suffix.lower()) for p in paths} - {None}
    if any(re.search(r"\.(spec|test)\.|(^|/)tests?/", p) for p in paths):
        areas.add("test")
    cases, hits = load(study), []
    for row in read_index(study):
        case = cases.get(row["id"])
        meta = case["meta"] if case else {}
        if meta.get("status") == "deprecated" or row["rule"].startswith("deprecated"):
            continue
        tags = parse_list(meta.get("tags", "")) or row["tags"]
        trigger = (case["fields"].get("Trigger", "") if case else "").lower()
        why = [f"tag {t}" for t in tags if len(t) >= 2 and has_token(hay, t.lower())]
        why += [f"trigger {i}" for i in sorted(idents) if len(i) >= 3 and has_token(trigger, i)]
        if not why:                                   # an area-only match never fills a slot
            continue
        area_hit = (meta.get("area") or row["area"]) in areas
        conf = meta.get("confidence") or row["confidence"]
        hits.append(((area_hit, conf, meta.get("last_seen", "")), row["id"], conf, row["rule"], why))
    hits.sort(key=lambda h: h[0], reverse=True)
    return hits[:5]


def search(study, query):
    toks = {t for t in re.findall(r"[\w./:-]{3,}", query.lower())}
    cases, out = load(study), []
    for row in read_index(study):
        case = cases.get(row["id"])
        hay = (" ".join(map(str, row.values())) + " " + (case["text"] if case else "")).lower()
        score = sum(1 for t in toks if t in hay) + (2 if query.lower() in hay else 0)
        if score:
            status = case["meta"].get("status", "?") if case else "no file"
            out.append((score, row["confidence"], row["id"], row["type"], row["area"], status, row["rule"]))
    out.sort(key=lambda r: (r[0], r[1]), reverse=True)
    return out[:10]


# ---------- lint ----------

def lint_case(cid, case, ids):
    err, warn = [], []
    m, f = case["meta"], case["fields"]
    for k in KEYS:
        if k not in m:
            err.append(f"frontmatter key missing: {k}")
    for k, allowed in ALLOWED.items():
        if k in m and m[k] not in allowed:
            err.append(f"{k}: {m[k]!r} not in {sorted(allowed)}")
    if m.get("id") not in (None, cid):
        err.append(f"id {m.get('id')!r} ≠ file name {cid!r}")
    if "area" in m and not cid.startswith(m["area"] + "-"):
        err.append(f"id must be <area>-<slug> with area {m['area']!r}")
    elif len(cid.split("-", 1)[-1].split("-")) > 4:
        warn.append("slug longer than 4 words")
    if "stack" in m and not m["stack"]:
        err.append("stack empty (use any)")
    if "recurrence" in m and not (m["recurrence"].isdigit() and int(m["recurrence"]) >= 1):
        err.append(f"recurrence {m['recurrence']!r} not an integer ≥1")
    for k in ("first_seen", "last_seen"):
        if k in m and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", m[k]):
            err.append(f"{k} {m[k]!r} not yyyy-mm-dd")
    tags = parse_list(m.get("tags", ""))
    if "tags" in m and not 2 <= len(tags) <= 6:
        err.append(f"tags: {len(tags)} (need 2–6)")
    src = parse_list(m.get("source", ""))
    if "source" in m and not src:
        err.append("source empty")
    for s in src:
        if not s.startswith(SOURCES):
            warn.append(f"source {s!r} is not one of {', '.join(SOURCES)}")
    sup = m.get("supersedes", "")
    if sup and sup != "[]" and sup not in ids:
        err.append(f"supersedes {sup!r}: no such case")
    if len(case["lines"]) > 25:
        err.append(f"{len(case['lines'])} lines (max 25)")
    for k in FIELDS:
        if k not in f and not (k == "Sweep" and m.get("type") not in ("bug", "gotcha")):
            err.append(f"body field missing: **{k}**")
    if "Rule" in f and "\n" in f["Rule"].strip():
        err.append("Rule spans several lines (one imperative line)")
    if "Trigger" in f and not (re.search(r"[`\"']", f["Trigger"]) or IDENT.search(f["Trigger"])):
        err.append("Trigger holds no greppable token")
    body = "\n".join(case["lines"])
    if NARRATIVE.search(body):
        warn.append(f"narrative: {NARRATIVE.search(body).group(0)!r}")
    s = SECRET.search(body)
    if s:
        err.append(f"secret/hostname/personal data: {s.group(0)!r}")
    return err, warn


def lint(study):
    cases, rows = load(study), read_index(study)
    issues = []
    for cid, case in cases.items():
        e, w = lint_case(cid, case, set(cases))
        issues += [(cid, "error", x) for x in e] + [(cid, "warn", x) for x in w]
    seen = {}
    for r in rows:
        seen.setdefault(r["id"], []).append(r)
    for cid in cases:
        if cid not in seen:
            issues.append((cid, "error", "no index row (invisible to recall)"))
    for cid, rs in seen.items():
        if len(rs) > 1:
            issues.append((cid, "error", f"{len(rs)} index rows (lines {', '.join(str(r['line']) for r in rs)})"))
        if cid not in cases:
            issues.append((cid, "error", f"index row line {rs[0]['line']} has no case file"))
            continue
        r, m, rule = rs[0], cases[cid]["meta"], cases[cid]["fields"].get("Rule", "").strip()
        for k in ("type", "area", "confidence"):
            if m.get(k) and r[k] != m[k]:
                issues.append((cid, "error", f"index {k} {r[k]!r} ≠ case {m[k]!r}"))
        want_dep = m.get("status") == "deprecated"
        if want_dep and not r["rule"].startswith("deprecated → "):
            issues.append((cid, "error", "deprecated case: index rule cell must start with 'deprecated → <id>'"))
        elif not want_dep and r["rule"] != rule:
            issues.append((cid, "error", "index rule cell ≠ case Rule line (verbatim)"))
    return issues, len(cases)


# ---------- promote ----------

def splice(root, name, block=None, apply=False):
    cmd = ["node", str(howls_lib("splice-marker.mjs")), name] + (["--get"] if block is None else ["--block", "-"])
    cmd += ["--apply"] if apply else []
    r = subprocess.run(cmd, input=None if block is None else block + "\n", capture_output=True, text=True, cwd=root)
    if r.returncode == 2 and block is not None:
        die(r.stderr.strip())
    return r.returncode, r.stdout, r.stderr


def udiff(label, a, b):
    return "".join(difflib.unified_diff(a.splitlines(True), b.splitlines(True), f"a/{label}", f"b/{label}"))


def add_pitfall(block_lines, line, cid):
    """Insert line under ## Known pitfalls (replacing the placeholder); None when already there."""
    if any(f"(case {cid})" in l for l in block_lines):
        return None
    i = block_lines.index("## Known pitfalls") if "## Known pitfalls" in block_lines else None
    if i is None:                                     # section missing: add it before the close marker
        return block_lines[:-1] + ["", "## Known pitfalls", "", line, block_lines[-1]]
    j = i + 1
    while j < len(block_lines) - 1 and not block_lines[j].startswith("## "):
        j += 1
    body = [l for l in block_lines[i + 1:j] if l.strip() and l.strip() != "- none yet" and not l.startswith("- <")]
    tail = [""] if j < len(block_lines) - 1 else []
    return block_lines[:i + 1] + [""] + body + [line] + tail + block_lines[j:]


def promote(root, study, cid, apply):
    p = study / "cases" / f"{cid}.md"
    if not p.is_file():
        die(f"no case {cid} in {study / 'cases'}", 1)
    case = read_case(p)
    m, rule = case["meta"], case["fields"].get("Rule", "").strip()
    if m.get("confidence") != "0.7":
        die(f"promote refused: {cid} has confidence {m.get('confidence')} (needs 0.7)", 1)
    if m.get("status") == "deprecated":
        die(f"promote refused: {cid} is deprecated", 1)
    if not rule:
        die(f"promote refused: {cid} has no Rule line", 1)
    line, out = f"- {rule} (case {cid})", []
    rc, cur, err = splice(root, "AGENTS.md")
    if rc == 0:
        new = add_pitfall(cur.rstrip("\n").split("\n"), line, cid)
        if new is None:
            out.append("AGENTS.md: pitfall already present")
            target = "AGENTS.md (up to date)"
        else:
            rc2, so, _ = splice(root, "AGENTS.md", "\n".join(new), apply)
            out.append(so.rstrip("\n"))
            target = "AGENTS.md"
    elif "unbalanced" in err:
        die("AGENTS.md: unbalanced markers — fix by hand", 1)
    else:                                             # fallback: ## Pitfalls in CLAUDE.md
        c = root / "CLAUDE.md"
        old = c.read_text(encoding="utf-8") if c.exists() else ""
        if line in old.split("\n"):
            out.append("CLAUDE.md: pitfall already present")
        else:
            ls = old.rstrip("\n").split("\n") if old else []
            if "## Pitfalls" in ls:
                j = ls.index("## Pitfalls") + 1
                while j < len(ls) and not ls[j].startswith("#"):
                    j += 1
                while j > 0 and not ls[j - 1].strip():
                    j -= 1
                ls = ls[:j] + ([""] if ls[j - 1] == "## Pitfalls" else []) + [line] + ls[j:]
            else:
                ls += ([""] if ls else []) + ["## Pitfalls", "", line]
            new_text = "\n".join(ls) + "\n"
            out.append(udiff("CLAUDE.md", old, new_text).rstrip("\n"))
            out.append("CLAUDE.md: pitfall added" + ("" if apply else " (plan)"))
            if apply:
                c.write_text(new_text, encoding="utf-8")
        out.append("no howl:context block in AGENTS.md → suggest pm-init context")
        target = "CLAUDE.md ## Pitfalls"
    if m.get("status") != "promoted":
        new_case = re.sub(r"(?m)^status:.*$", "status: promoted", case["text"], count=1)
        out.append(udiff(f".howl/pm/study/cases/{cid}.md", case["text"], new_case).rstrip("\n"))
        if apply:
            p.write_text(new_case, encoding="utf-8")
    out.append(f"promote: {cid} → {target} ({'applied' if apply else 'plan; rerun with --apply after the user confirms'})")
    return out


# ---------- self-check ----------

CASE = """---
id: {id}
type: gotcha
area: {area}
stack: any
scope: project
tags: [{tags}]
confidence: {conf}
recurrence: 1
first_seen: 2026-01-01
last_seen: {seen}
source: [run demo]
status: {status}
supersedes:
---
**Trigger**: {trigger}
**Root cause**: a cause.
**Fix**: a fix.
**Sweep**: none
**Rule**: {rule}
**Evidence**: commit abc123
"""


def self_check():
    tmp = Path(tempfile.mkdtemp())
    try:
        root, study = tmp, tmp / ".howl/pm/study"
        (study / "cases").mkdir(parents=True)
        specs = [("db-search-path", "db", "42704, migrate deploy", "0.7", "2026-03-01", "resolved",
                  '`type "geometry" does not exist` in schema.prisma', "Prefix extension types with their schema."),
                 ("build-npx-alias", "build", "npx tsc, pn dlx", "0.3", "2026-02-01", "open",
                  "`npx tsc` downloads a stranger package", "Use `npm exec -- <bin>`, not npx."),
                 ("db-old-way", "db", "42704, legacy", "0.7", "2026-01-01", "deprecated",
                  "`42704` old", "Old rule.")]
        rows = []
        for cid, area, tags, conf, seen, status, trig, rule in specs:
            (study / "cases" / f"{cid}.md").write_text(CASE.format(id=cid, area=area, tags=tags, conf=conf, seen=seen,
                                                                   status=status, trigger=trig, rule=rule))
            cell = f"deprecated → db-search-path" if status == "deprecated" else rule
            rows.append(f"| {cid} | gotcha | {area} | {tags} | {conf} | {cell} |")
        (study / "index.md").write_text("# Study index\n\n| id | type | area | tags | confidence | rule |\n"
                                        "| --- | --- | --- | --- | --- | --- |\n" + "\n".join(rows) + "\n")

        def check(cond, msg, extra=""):
            if not cond:
                print(f"fail: {msg}\n{extra}")
                sys.exit(1)

        ids = lambda hs: [h[1] for h in hs]
        check(ids(recall(study, "deploy fails with 42704", [])) == ["db-search-path"], "tag hit, deprecated out")
        check(ids(recall(study, "edit prisma", ["prisma/schema.prisma"])) == ["db-search-path"], "trigger hit via path")
        check(ids(recall(study, "add a column", ["db/x.sql"])) == [], "area-only never fills a slot")
        check(ids(recall(study, "npx tsc then 42704", ["a.sql"]))[0] == "db-search-path", "rank: area, confidence")
        check([r[2] for r in search(study, "npx")] == ["build-npx-alias"], "search")
        issues, n = lint(study)
        check(n == 3 and not [i for i in issues if i[1] == "error"], "clean fixtures lint", issues)
        (study / "cases/build-npx-alias.md").write_text(
            (study / "cases/build-npx-alias.md").read_text().replace("type: gotcha", "type: oops")
            .replace("commit abc123", "see http://intra.example"))
        (study / "cases/db-orphan.md").write_text(CASE.format(id="db-orphan", area="db", tags="a, b", conf="0.3",
                                                              seen="2026-01-01", status="open", trigger="`x`", rule="R."))
        msgs = " | ".join(f"{i[0]}: {i[2]}" for i in lint(study)[0])
        for want in ("type: 'oops'", "secret/hostname", "db-orphan: no index row", "index type"):
            check(want in msgs, f"lint must flag {want}", msgs)
        (study / "cases/db-orphan.md").unlink()
        agents = root / "AGENTS.md"
        agents.write_text("# p\n\nkeep\n\n<!-- howl:context -->\n<!-- prov -->\n## Running and verifying\n\n- none yet\n\n"
                          "## Known pitfalls\n\n- none yet\n<!-- /howl:context -->\ntail\n")
        before = agents.read_text()
        try:
            with contextlib.redirect_stderr(io.StringIO()):
                promote(root, study, "build-npx-alias", False)
            check(False, "0.3 must be refused")
        except SystemExit as e:
            check(e.code == 1, "refuse exit 1")
        out = promote(root, study, "db-search-path", False)
        check(agents.read_text() == before and out[-1].endswith("--apply after the user confirms)"), "plan writes nothing",
              "\n".join(out))
        promote(root, study, "db-search-path", True)
        t = agents.read_text()
        want = "## Known pitfalls\n\n- Prefix extension types with their schema. (case db-search-path)\n<!-- /howl:context -->\ntail\n"
        check(t.endswith(want) and t.startswith("# p\n\nkeep\n") and "- none yet\n<!--" not in t, "promote line", t)
        check("status: promoted" in (study / "cases/db-search-path.md").read_text(), "status promoted")
        out = promote(root, study, "db-search-path", True)
        check(agents.read_text() == t and "pitfall already present" in out[0], "promote idempotent", "\n".join(out))
        agents.unlink()
        promote(root, study, "db-search-path", True)
        check("## Pitfalls\n\n- Prefix extension types" in (root / "CLAUDE.md").read_text(), "CLAUDE.md fallback")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("self-check: ok (recall tag/trigger/area-only/deprecated/rank, search, lint clean + 4 faults, "
          "promote refuse/plan/apply/idempotent/CLAUDE.md fallback)")


def main():
    if sys.argv[1:] == ["--self-check"]:
        return self_check()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["recall", "search", "lint", "promote"])
    ap.add_argument("words", nargs="*")
    ap.add_argument("--root")
    ap.add_argument("--paths", nargs="*", default=[])
    ap.add_argument("--diff", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--self-check", action="store_true")
    a = ap.parse_args()
    if a.root:
        root = Path(a.root)
    else:
        r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
        root = Path(r.stdout.strip() or ".")
    root = root.resolve()
    study = root / ".howl/pm/study"
    if a.cmd != "promote" and not (study / "index.md").is_file():
        print(f"{a.cmd}: no {study / 'index.md'} — run pm-init context")
        sys.exit(0 if a.cmd != "lint" else 1)
    text = " ".join(a.words)
    if a.cmd == "recall":
        paths = list(a.paths)
        if a.diff:
            r = subprocess.run(["git", "-C", str(root), "diff", "--name-only", "HEAD"], capture_output=True, text=True)
            paths += r.stdout.split()
        if not text and not paths:
            die("recall needs an intent or --paths")
        hits = recall(study, text, paths)
        if not hits:
            print("recall: none")
            return
        print(f"### Recall — {text or ', '.join(paths)}\n")
        for _, cid, conf, rule, why in hits:
            print(f"- {cid} · {conf}\n  - {rule}")
        print(f"\nrecall: {', '.join(h[1] for h in hits)} (matched: "
              + "; ".join(f"{h[1]} ← {', '.join(h[4][:2])}" for h in hits) + ")")
    elif a.cmd == "search":
        if not text:
            die("search needs a query")
        res = search(study, text)
        for score, conf, cid, typ, area, status, rule in res:
            print(f"- {cid} · {typ} · {area} · {conf} · {status}\n  - {rule}")
        print(f"search: {len(res)} hit(s)")
    elif a.cmd == "lint":
        issues, n = lint(study)
        for cid, lvl, msg in issues:
            print(f"{cid}: {lvl}: {msg}")
        e = sum(1 for i in issues if i[1] == "error")
        print(f"lint: {n} cases, {e} error(s), {len(issues) - e} warning(s)")
        sys.exit(1 if e else 0)
    else:
        if len(a.words) != 1:
            die("promote needs exactly one <id>")
        print("\n".join(l for l in promote(root, study, a.words[0], a.apply) if l))


if __name__ == "__main__":
    main()
