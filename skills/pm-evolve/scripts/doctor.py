#!/usr/bin/env python3
"""pm-evolve doctor: check every project skill (<core>-x-* override, <role>-x-* custom) against the core skills
installed now, per references/doctor.md §1–§4. Read-only: prints the table, never edits or deletes.

  doctor.py [--dir DIR]       table "skill · kind · core · verdict · evidence · decision", then "doctor: ..."
  doctor.py --self-check      run against fixtures in a temp dir

DIR defaults to the git toplevel of the cwd. Cores are located with howls-lib find-skill.sh (lookup: HOWLS_LIB,
then <skills dir>/howls-lib/scripts, ~/.agents/skills/howls-lib/scripts, ~/.claude/skills/howls-lib/scripts).
Not checked here (judgement): "role breach" of a body doing another role's work.
Exit 0 every skill applies · 1 n items need the user · 2 bad args or missing howls-lib.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL = Path(os.path.realpath(__file__)).parent.parent
ROLES = ("pm", "ba", "dev", "tester", "devops")
DECISION = {"applies": "keep", "conflict": "edit (re-anchor)", "duplicate": "delete", "orphan": "delete",
            "stale citation": "edit", "malformed name": "edit (rename) or delete", "missing hint": "edit",
            "old layout": "move", "broken link": "fix", "missing link": "fix"}


def die(msg):
    print(f"doctor: {msg}", file=sys.stderr)
    sys.exit(2)


def howls_lib(script):
    env = os.environ.get("HOWLS_LIB")
    cands = [Path(env)] if env else [SKILL.parent / "howls-lib/scripts",
                                     Path.home() / ".agents/skills/howls-lib/scripts",
                                     Path.home() / ".claude/skills/howls-lib/scripts"]
    for d in cands:
        if (d / script).is_file():
            return d / script
    die(f"howls-lib {script} not found in {', '.join(map(str, cands))}; install howls-lib or set HOWLS_LIB")


def frontmatter(text):
    """Flat frontmatter → dict of raw values; 'supersedes' → list of (rule, fragment); metadata.version kept."""
    lines = text.split("\n")
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        return {}
    fm, key = {"supersedes": []}, None
    for line in lines[1:lines.index("---", 1)]:
        m = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if m:
            key, val = m.group(1), m.group(2).strip()
            if key != "supersedes":
                fm[key] = val.strip("'\"")
            continue
        m = re.match(r"^\s+-\s*rule\s+(\d+)\s*:\s*\"(.*)\"\s*$", line)
        if key == "supersedes" and m:
            fm["supersedes"].append((m.group(1), m.group(2)))
        m = re.match(r"^\s+version:\s*(\S+)", line)
        if key == "metadata" and m:
            fm["metadata.version"] = m.group(1).strip("'\"")
    return fm


def find_core(name, root):
    r = subprocess.run(["bash", str(howls_lib("find-skill.sh")), name, "--root", str(root)],
                       capture_output=True, text=True)
    if r.returncode == 2:
        die(r.stderr.strip())
    return Path(r.stdout.split("\n")[0]) if r.returncode == 0 and r.stdout.strip() else None


def core_version(skill_md):
    d = skill_md.parent
    for _ in range(3):
        pj = d / ".claude-plugin/plugin.json"
        if pj.is_file():
            try:
                return json.loads(pj.read_text(encoding="utf-8")).get("version", "unknown")
            except ValueError:
                return "unknown"
        d = d.parent
    return frontmatter(skill_md.read_text(encoding="utf-8")).get("metadata.version", "unknown")


def rules_count(text):
    m = re.search(r"(?ms)^## Rules\s*$(.*?)(?=^## |\Z)", text)
    return len(re.findall(r"(?m)^\d+\.\s", m.group(1))) if m else 0


def member_cases(text, root):
    m = re.search(r"(?ms)^## Cases\s*$(.*?)(?=^## |\Z)", text)
    ids = re.findall(r"(?m)^\|\s*([a-z0-9]+-[a-z0-9-]+)\s*\|", m.group(1)) if m else []
    return [root / ".howl/pm/study/cases" / f"{i}.md" for i in ids]


def case_tokens(path):
    text = path.read_text(encoding="utf-8")
    tags = re.search(r"(?m)^tags:\s*\[(.*)\]", text)
    toks = {t.strip() for t in tags.group(1).split(",")} if tags else set()
    rule = re.search(r"(?m)^\*\*Rule\*\*:\s*(.*)$", text)
    if rule:
        toks |= set(re.findall(r"`([^`]+)`", rule.group(1)))
    # ponytail: drop plain single words and howls skill names — they sit in every core and make "duplicate" noise
    return {t for t in toks if len(t) >= 3 and not re.fullmatch(r"[a-z]+", t)
            and not re.fullmatch(r"(?:" + "|".join(ROLES) + r")-[a-z-]+", t)}


def commands(text):
    m = re.search(r"(?ms)^## Input / Output\s*$(.*?)(?=^## |\Z)", text)
    if not m:
        return set()
    return {c.group(1) for c in re.finditer(r"(?m)^\|\s*`([a-z][\w-]*)", m.group(1))}


def check(root, name):
    """→ (kind, core, [verdicts], [evidence])."""
    ag, cl = root / ".agents/skills" / name, root / ".claude/skills" / name
    verdicts, evidence = [], []
    if cl.is_symlink() and not cl.exists():
        verdicts.append("broken link")
    elif cl.is_dir() and not cl.is_symlink():
        verdicts.append("old layout")
    elif ag.is_dir() and not cl.is_symlink():
        verdicts.append("missing link")
    md = ag / "SKILL.md" if (ag / "SKILL.md").is_file() else cl / "SKILL.md"
    left = name.split("-x-", 1)[0]
    kind = "custom" if left in ROLES else "override"
    if not md.is_file():
        evidence.append("no SKILL.md")
        return kind, "—", verdicts or ["broken link"], evidence
    text = md.read_text(encoding="utf-8")
    fm = frontmatter(text)
    if fm.get("name") != name or "-x-" not in name or (kind == "override" and not left.startswith(tuple(r + "-" for r in ROLES))):
        evidence.append(f"frontmatter name {fm.get('name')!r}" if fm.get("name") != name else "not <core>-x-<slug> / <role>-x-<slug>")
        return kind, "—", ["malformed name"] + verdicts, evidence
    core = "—"
    if kind == "override":
        core = left
        cmd = find_core(left, root)
        if cmd is None:
            verdicts.insert(0, "orphan")
            evidence.append(f"no core {left} installed")
        else:
            ctext = cmd.read_text(encoding="utf-8")
            gone = [f"rule {n}" for n, frag in fm["supersedes"] if frag not in ctext]
            if gone:
                verdicts.insert(0, "conflict")
                evidence.append(f"fragment gone: {', '.join(gone)}")
            else:
                refs = ctext + "".join(p.read_text(encoding="utf-8") for p in sorted((cmd.parent / "references").glob("*.md")))
                toks = set()
                for c in member_cases(text, root):
                    if c.is_file():
                        toks |= case_tokens(c)
                found = sorted(t for t in toks if t in refs)
                if len(found) >= 2:
                    verdicts.insert(0, "duplicate")
                    evidence.append(f"core has {', '.join(found[:3])}")
            inst = core_version(cmd)
            if fm.get("core_version") and fm.get("core_version") != inst:
                evidence.append(f"core_version {fm['core_version']} ≠ installed {inst}")
    else:
        for cname, n in set(re.findall(r"`?((?:" + "|".join(ROLES) + r")-[a-z][a-z-]*)`? rule (\d+)", text)):
            if "-x-" in cname:
                continue
            cmd = find_core(cname, root)
            if cmd and int(n) > rules_count(cmd.read_text(encoding="utf-8")):
                verdicts.append("stale citation")
                evidence.append(f"{cname} rule {n} > {rules_count(cmd.read_text(encoding='utf-8'))} rules")
    cmds = commands(text)
    hint = {p.strip().split(" ")[0] for p in fm.get("argument-hint", "").split("|") if p.strip()}
    if len(cmds) >= 2 and hint != cmds:
        verdicts.append("missing hint")
        evidence.append(f"commands {sorted(cmds)} vs argument-hint {sorted(hint)}")
    return kind, core, verdicts or ["applies"], evidence


def run(root):
    names = set()
    for d in (root / ".agents/skills", root / ".claude/skills"):
        if d.is_dir():
            names |= {p.name for p in d.iterdir() if "-x-" in p.name and (p.is_dir() or p.is_symlink())}
    rows, need = [], 0
    for name in sorted(names):
        kind, core, verdicts, ev = check(root, name)
        need += verdicts != ["applies"]
        dec = " / ".join(dict.fromkeys(DECISION[v] for v in verdicts))
        rows.append(f"| {name} | {kind} | {core} | {', '.join(verdicts)} | {'; '.join(ev) or '—'} | {dec} |")
    drafts = [p.parent.name for p in root.glob(".howl/*/evolve/*/SKILL.md") if p.parent.name not in names]
    out = ["| skill | kind | core | verdict | evidence | decision |", "| --- | --- | --- | --- | --- | --- |"] + rows
    if drafts:
        out.append(f"drafted, not installed ({len(drafts)}): {', '.join(sorted(drafts))}")
    out.append(f"doctor: {'ok' if not need else f'{need} items need you'} ({len(names)} project skills)")
    return out, 1 if need else 0


def self_check():
    tmp = Path(tempfile.mkdtemp())
    saved = {k: os.environ.get(k) for k in ("HOME", "CLAUDE_CONFIG_DIR", "CODEX_HOME")}
    try:
        home, root = tmp / "home", tmp / "proj"
        os.environ.update(HOME=str(home), CLAUDE_CONFIG_DIR=str(home / ".claude"), CODEX_HOME=str(home / ".codex"))
        plug = home / ".claude/plugins/cache/m/howls-dev/2.0.0"
        w = lambda p, s: (p.parent.mkdir(parents=True, exist_ok=True), p.write_text(s))
        w(plug / ".claude-plugin/plugin.json", '{"version": "2.0.0"}')
        w(plug / "skills/dev-implement/SKILL.md", "---\nname: dev-implement\n---\n## Rules\n1. Use javax filter here.\n2. Two.\n")
        w(plug / "skills/dev-implement/references/x.md", "jakarta.servlet and `Filter` covered\n")
        sk = lambda n, extra="", body="": w(root / ".agents/skills" / n / "SKILL.md", f"---\nname: {n}\n{extra}---\n{body}")
        sk("dev-implement-x-ok", 'supersedes:\n  - rule 1: "Use javax filter"\ncore_version: 1.0.0\n')
        sk("dev-implement-x-conf", 'supersedes:\n  - rule 1: "text that is gone"\n')
        sk("dev-implement-x-dup", "supersedes: []\n", "## Cases\n| id | confidence | rule |\n| --- | --- | --- |\n| backend-a | 0.7 | r |\n")
        w(root / ".howl/pm/study/cases/backend-a.md", "---\ntags: [jakarta.servlet, Filter]\n---\n**Rule**: Use `Filter`.\n")
        sk("tester-run-x-orph")
        sk("dev-x-cite", "", "Per dev-implement rule 5 do this.\n")
        sk("dev-x-hint", "", "## Input / Output\n| Command | x |\n| --- | --- |\n| `a <x>` | y |\n| `b` | z |\n")
        sk("foo-x-bar")
        w(root / ".claude/skills/dev-x-old/SKILL.md", "---\nname: dev-x-old\n---\n")
        (root / ".claude/skills/dev-x-gone").symlink_to("../../.agents/skills/dev-x-gone")
        for n in ("dev-implement-x-ok", "dev-implement-x-conf", "dev-implement-x-dup", "tester-run-x-orph",
                  "dev-x-cite", "dev-x-hint", "foo-x-bar"):
            (root / ".claude/skills" / n).symlink_to(f"../../.agents/skills/{n}")
        sk("dev-x-nolink")
        w(root / ".howl/dev/evolve/dev-x-draft/SKILL.md", "---\nname: dev-x-draft\n---\n")
        out, rc = run(root)
        got = {l.split(" | ")[0][2:]: l.split(" | ")[3] for l in out if l.startswith("| ") and "---" not in l and "skill |" not in l}
        want = {"dev-implement-x-ok": "applies", "dev-implement-x-conf": "conflict", "dev-implement-x-dup": "duplicate",
                "tester-run-x-orph": "orphan", "dev-x-cite": "stale citation", "dev-x-hint": "missing hint",
                "foo-x-bar": "malformed name", "dev-x-old": "old layout", "dev-x-gone": "broken link",
                "dev-x-nolink": "missing link"}
        bad = {k: (got.get(k), v) for k, v in want.items() if got.get(k) != v}
        ok_row = next(l for l in out if l.startswith("| dev-implement-x-ok"))
        if bad or rc != 1 or "core_version 1.0.0 ≠ installed 2.0.0" not in ok_row or "dev-x-draft" not in out[-2] \
                or out[-1] != "doctor: 9 items need you (10 project skills)":
            print("fail:", bad, "\n" + "\n".join(out))
            sys.exit(1)
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        shutil.rmtree(tmp, ignore_errors=True)
    print("self-check: ok (applies + version evidence, conflict, duplicate, orphan, stale citation, missing hint, "
          "malformed, old layout, broken link, missing link, drafts)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir")
    ap.add_argument("--self-check", action="store_true")
    a = ap.parse_args()
    if a.self_check:
        return self_check()
    if a.dir:
        root = Path(a.dir)
    else:
        r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
        root = Path(r.stdout.strip() or ".")
    if not root.is_dir():
        die(f"no such dir: {root}")
    out, rc = run(root.resolve())
    print("\n".join(out))
    sys.exit(rc)


if __name__ == "__main__":
    main()
