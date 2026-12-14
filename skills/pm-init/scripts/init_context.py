#!/usr/bin/env python3
"""pm-init context: .howl/ skeleton, howl:context block in AGENTS.md + CLAUDE.md, Playwright wrapper + .mcp.json.

  init_context.py [--dir DIR] --plan                 show every change (diffs + statuses), write nothing (default)
  init_context.py [--dir DIR] --apply [flags]        write the changes the plan showed
      --running FILE      bullet lines for "## Running and verifying" (caveats the agent read from README /
                          .howl/dev/project.md); absent → keep the current section, else "- none yet"
      --replace-wrapper   replace a .howl/bin/playwright-mcp.sh that differs from the template (after the user said yes)
      --replace-mcp       replace another mcpServers.playwright entry (after the user said yes)
      --move-legacy       move "## Pitfalls" lines of CLAUDE.md into the AGENTS.md Known pitfalls (after the user said yes)
  init_context.py --self-check                       run against fixtures in a temp dir

DIR defaults to the git toplevel of the cwd. Needs node + howls-lib splice-marker.mjs (lookup: HOWLS_LIB, then
<skills dir>/howls-lib/scripts, ~/.agents/skills/howls-lib/scripts, ~/.claude/skills/howls-lib/scripts).
Never runs builds, never commits. Exit 0 ok · 1 something needs a hand fix (unbalanced markers, invalid .mcp.json)
· 2 bad args / missing howls-lib. Last line: "init: plan|applied — ...".
"""
import argparse
import datetime
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL = Path(os.path.realpath(__file__)).parent.parent
OPEN, CLOSE = "<!-- howl:context -->", "<!-- /howl:context -->"
PROVENANCE = r"^<!-- Managed by pm-init · generated "
CLAUDE_BLOCK = "\n".join([
    OPEN,
    "<!-- Managed by pm-init · working rules live in AGENTS.md; edit outside the markers only. -->",
    "@AGENTS.md",
    CLOSE,
])
MCP_ENTRY = {"command": "bash", "args": [".howl/bin/playwright-mcp.sh"]}
NONE_YET = "- none yet"


def howls_lib(script):
    """Path of a howls-lib script; exit 2 when the library is not installed."""
    env = os.environ.get("HOWLS_LIB")
    cands = [Path(env)] if env else [SKILL.parent / "howls-lib/scripts",
                                     Path.home() / ".agents/skills/howls-lib/scripts",
                                     Path.home() / ".claude/skills/howls-lib/scripts"]
    for d in cands:
        if (d / script).is_file():
            return d / script
    _die(f"howls-lib {script} not found in {', '.join(map(str, cands))}; install howls-lib or set HOWLS_LIB")


def _die(msg):
    print(f"init_context: {msg}", file=sys.stderr)
    sys.exit(2)


def splice(d, name, block, title="", ignore=None, apply=False, get=False):
    """Run splice-marker.mjs on d/name (diff labels stay relative); returns (exit code, stdout)."""
    cmd = ["node", str(howls_lib("splice-marker.mjs")), name]
    if get:
        cmd.append("--get")
    else:
        cmd += ["--block", "-"] + (["--title", title] if title else []) + (["--ignore", ignore] if ignore else [])
        cmd += ["--apply"] if apply else []
    r = subprocess.run(cmd, input=None if get else block + "\n", capture_output=True, text=True, cwd=d)
    if r.returncode == 2:
        _die(r.stderr.strip())
    return r.returncode, r.stdout


def section(lines, heading):
    """(start, end) of the body of '## heading' inside block lines: after the heading up to the next ## or the close."""
    i = lines.index(heading)
    j = i + 1
    while j < len(lines) and not lines[j].startswith("## ") and lines[j] != CLOSE:
        j += 1
    return i + 1, j


def set_section(lines, heading, body):
    a, b = section(lines, heading)
    return lines[:a] + body + lines[b:]


def bullets_body(bullets, last):
    return [""] + bullets + ([] if last else [""])


def legacy_pitfalls(text):
    """'- ' lines of a '## Pitfalls' section outside the markers → (lines, (start, end) line range incl. heading)."""
    lines, inside = text.split("\n"), False
    for i, line in enumerate(lines):
        inside = (inside or line == OPEN) and line != CLOSE
        if not inside and line.strip() == "## Pitfalls":
            j = i + 1
            while j < len(lines) and not lines[j].startswith("#"):
                j += 1
            return [l for l in lines[i + 1:j] if l.startswith("- ")], (i, j)
    return [], None


def git_sha(d):
    r = subprocess.run(["git", "-C", str(d), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else "none"


def build_block(d, running, legacy):
    tpl = (SKILL / "templates/AGENTS.template.md").read_text(encoding="utf-8").split("\n")
    title = tpl[0].replace("<project>", d.name)
    block = tpl[tpl.index(OPEN):tpl.index(CLOSE) + 1]
    block[1] = block[1].replace("<YYYY-MM-DD>", datetime.date.today().isoformat()).replace("<sha>", git_sha(d))
    rc, cur = splice(d, "AGENTS.md", "", get=True)
    cur = cur.rstrip("\n").split("\n") if rc == 0 else None
    if running is not None:
        body = bullets_body([l for l in running.splitlines() if l.strip()] or [NONE_YET], last=False)
    elif cur and "## Running and verifying" in cur:
        a, b = section(cur, "## Running and verifying")
        body = cur[a:b]
    else:
        body = bullets_body([NONE_YET], last=False)
    block = set_section(block, "## Running and verifying", body)
    if cur and "## Known pitfalls" in cur:
        a, b = section(cur, "## Known pitfalls")
        pit = cur[a:b]
    else:
        pit = bullets_body([NONE_YET], last=True)
    if legacy:
        kept = [l for l in pit if l.strip() and l.strip() != NONE_YET]
        pit = [""] + kept + [l for l in legacy if l not in kept]
    block = set_section(block, "## Known pitfalls", pit)
    return title, "\n".join(block)


def udiff(label, a, b):
    return "".join(difflib.unified_diff(a.splitlines(True), b.splitlines(True), f"a/{label}", f"b/{label}"))


def ensure_file(path, content, apply, out, label):
    if path.exists():
        out.append(f"{label}: present")
        return 0
    out.append(f"{label}: created" + ("" if apply else " (plan)"))
    if apply:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return 1


def index_template():
    p = SKILL.parent / "pm-case-study/templates/index.template.md"
    if p.is_file():
        return p
    r = subprocess.run(["bash", str(howls_lib("find-skill.sh")), "pm-case-study"], capture_output=True, text=True)
    if r.returncode == 0:
        return Path(r.stdout.split("\n")[0]).parent / "templates/index.template.md"
    _die("pm-case-study templates/index.template.md not found")


def run(d, apply=False, running=None, replace_wrapper=False, replace_mcp=False, move_legacy=False):
    """Returns (output lines, exit code)."""
    out, writes, hand = [], 0, 0
    # 1. .howl/ skeleton
    writes += ensure_file(d / ".howl/pm/runs/done/INDEX.md", "", apply, out, ".howl/pm/runs/done/INDEX.md")
    writes += ensure_file(d / ".howl/pm/study/index.md", index_template().read_text(encoding="utf-8"), apply, out,
                          ".howl/pm/study/index.md")
    # 2. legacy pitfalls (read before the blocks are built)
    claude = d / "CLAUDE.md"
    ctext = claude.read_text(encoding="utf-8") if claude.exists() else ""
    legacy, span = legacy_pitfalls(ctext)
    move = bool(legacy) and move_legacy
    # 3. AGENTS.md then CLAUDE.md
    title, block = build_block(d, running, legacy if move else None)
    for name, blk, ign in (("AGENTS.md", block, PROVENANCE), ("CLAUDE.md", CLAUDE_BLOCK, None)):
        rc, so = splice(d, name, blk, title=title, ignore=ign, apply=apply)
        lines = so.rstrip("\n").split("\n")
        out += lines[:-1]
        out.append(f"{name}: {lines[-1].split(': ', 1)[1]}")
        hand += rc
        writes += not lines[-1].endswith("up to date") and rc == 0
    if legacy and move:
        new = claude.read_text(encoding="utf-8") if (apply and claude.exists()) else ctext
        _, span = legacy_pitfalls(new)
        nl = new.split("\n")
        a, b = span
        if a > 0 and nl[a - 1] == "":
            a -= 1
        moved = "\n".join(nl[:a] + nl[b:])
        out.append(udiff("CLAUDE.md", new, moved).rstrip("\n"))
        out.append(f"legacy pitfalls: moved {len(legacy)} lines" + ("" if apply else " (plan)"))
        writes += 1
        if apply:
            claude.write_text(moved, encoding="utf-8")
    elif legacy:
        out.append(f"legacy pitfalls: {len(legacy)} lines under '## Pitfalls' in CLAUDE.md — ask the user; "
                   "yes → rerun with --move-legacy, no → keep (report it)")
    else:
        out.append("legacy pitfalls: none")
    # 4. Playwright wrapper
    tpl = (SKILL / "templates/playwright-mcp.sh").read_text(encoding="utf-8")
    wrap = d / ".howl/bin/playwright-mcp.sh"
    # .mcp.json chỉ được trỏ vào wrapper đúng template (hoặc sắp được ghi) — không đăng ký script lạ chạy tự động
    wrapper_ok = not wrap.exists() or replace_wrapper or wrap.read_text(encoding="utf-8") == tpl
    if not wrap.exists():
        out.append("wrapper: created" + ("" if apply else " (plan)"))
        writes += 1
    elif wrap.read_text(encoding="utf-8") == tpl:
        out.append("wrapper: up to date")
    else:
        out.append(udiff(".howl/bin/playwright-mcp.sh", wrap.read_text(encoding="utf-8"), tpl).rstrip("\n"))
        if replace_wrapper:
            out.append("wrapper: refreshed" + ("" if apply else " (plan)"))
            writes += 1
        else:
            out.append("wrapper: differs — show the diff, ask; yes → rerun with --replace-wrapper")
    if apply and (not wrap.exists() or (replace_wrapper and wrap.read_text(encoding="utf-8") != tpl)):
        wrap.parent.mkdir(parents=True, exist_ok=True)
        wrap.write_text(tpl, encoding="utf-8")
        wrap.chmod(0o755)
    # 5. .mcp.json — only mcpServers.playwright changes
    mcp = d / ".mcp.json"
    raw = mcp.read_text(encoding="utf-8") if mcp.exists() else ""
    try:
        data = json.loads(raw) if raw.strip() else {}
        servers = data.setdefault("mcpServers", {})
        if not isinstance(data, dict) or not isinstance(servers, dict):
            raise ValueError
    except (ValueError, AttributeError):
        out.append(".mcp.json: invalid .mcp.json — fix by hand")
        hand += 1
        servers = None
    if servers is not None:
        cur = servers.get("playwright")
        status = ("entry up to date" if cur == MCP_ENTRY else "entry added" if cur is None
                  else "entry replaced" if replace_mcp else None)
        if status in ("entry added", "entry replaced") and not wrapper_ok:
            out.append(".mcp.json: skipped — wrapper differs from template; review it first (--replace-wrapper)")
        elif status is None:
            out.append(f".mcp.json: other playwright entry {json.dumps(cur)} vs {json.dumps(MCP_ENTRY)} — ask; "
                       "yes → rerun with --replace-mcp")
        elif status == "entry up to date":
            out.append(f".mcp.json: {status}")
        else:
            servers["playwright"] = MCP_ENTRY
            new = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
            out.append(udiff(".mcp.json", raw, new).rstrip("\n"))
            out.append(f".mcp.json: {status}" + ("" if apply else " (plan)"))
            writes += 1
            if apply:
                mcp.write_text(new, encoding="utf-8")
    mode = "applied" if apply else "plan"
    tail = "restart Claude so it loads .mcp.json" if apply and writes else ("rerun with --apply after the user confirms"
                                                                            if writes else "nothing to write")
    out.append(f"init: {mode} — {writes} change(s), {hand} need a hand fix; {tail}")
    return [l for l in out if l != ""], 1 if hand else 0


def self_check():
    tmp = Path(tempfile.mkdtemp())
    try:
        d = tmp / "proj"
        d.mkdir()
        git = ["git", "-C", str(d), "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]
        subprocess.run(["git", "init", "-q", str(d)], check=True)
        subprocess.run(git + ["commit", "-q", "--allow-empty", "-m", "init"], check=True)

        def check(cond, msg, out=None):
            if not cond:
                print(f"fail: {msg}\n" + "\n".join(out or []))
                sys.exit(1)

        out, rc = run(d)                                           # empty repo, plan
        check(rc == 0 and "AGENTS.md: created (plan)" in out and not (d / "AGENTS.md").exists(), "plan writes nothing", out)
        out, rc = run(d, apply=True)
        check(rc == 0 and (d / "AGENTS.md").read_text().startswith("# proj — agent guide\n\n" + OPEN), "created", out)
        check((d / "CLAUDE.md").read_text().endswith(CLAUDE_BLOCK + "\n"), "claude block", out)
        check(os.access(d / ".howl/bin/playwright-mcp.sh", os.X_OK), "wrapper chmod", out)
        check(json.loads((d / ".mcp.json").read_text())["mcpServers"]["playwright"] == MCP_ENTRY, "mcp entry", out)
        snap = {p: p.read_bytes() for p in d.rglob("*") if p.is_file() and ".git" not in p.parts}
        out, rc = run(d, apply=True)                               # re-run = no-op
        check("AGENTS.md: block up to date" in out and "CLAUDE.md: block up to date" in out, "re-run up to date", out)
        check(snap == {p: p.read_bytes() for p in snap}, "re-run changed bytes", out)
        # existing block: pitfalls + outside bytes kept, running from --running, provenance ignored
        a = d / "AGENTS.md"
        a.write_text("pre\n" + a.read_text().replace("- none yet\n" + CLOSE, "- keep me (case x-y)\n" + CLOSE)
                     .replace("generated ", "generated 1999-01-01 OLD ") + "post\n")
        out, rc = run(d, apply=True, running="- needs DB on :5432\n")
        t = a.read_text()
        check("AGENTS.md: block refreshed" in out and t.startswith("pre\n") and t.endswith("post\n"), "outside bytes", out)
        check("- keep me (case x-y)" in t and "- needs DB on :5432" in t and "1999" not in t, "sections", out)
        out, rc = run(d, apply=True)
        check("AGENTS.md: block up to date" in out and "- needs DB on :5432" in a.read_text(), "running kept", out)
        # .mcp.json: other servers kept; foreign playwright entry needs --replace-mcp; invalid → exit 1
        (d / ".mcp.json").write_text('{"mcpServers": {"x": {"command": "x"}, "playwright": {"command": "npx"}}}')
        out, rc = run(d, apply=True)
        check(any("other playwright entry" in l for l in out) and "npx" in (d / ".mcp.json").read_text(), "foreign entry", out)
        out, rc = run(d, apply=True, replace_mcp=True)
        m = json.loads((d / ".mcp.json").read_text())["mcpServers"]
        check(m["x"] == {"command": "x"} and m["playwright"] == MCP_ENTRY, "replace keeps others", out)
        (d / ".mcp.json").write_text("{nope")
        out, rc = run(d)
        check(rc == 1 and ".mcp.json: invalid .mcp.json — fix by hand" in out, "invalid json", out)
        (d / ".mcp.json").write_text(json.dumps({"mcpServers": {"playwright": MCP_ENTRY}}))
        # legacy pitfalls + unbalanced CLAUDE.md
        c = d / "CLAUDE.md"
        c.write_text(c.read_text() + "\n## Pitfalls\n\n- old rule (case a-b)\n")
        out, rc = run(d)
        check(any(l.startswith("legacy pitfalls: 1 lines") for l in out), "legacy detected", out)
        run(d, apply=True, move_legacy=True)
        check("- old rule (case a-b)" in a.read_text() and "## Pitfalls" not in c.read_text(), "legacy moved")
        c.write_text(c.read_text() + OPEN + "\n")
        out, rc = run(d)
        check(rc == 1 and "CLAUDE.md: unbalanced markers — fix by hand" in out, "unbalanced", out)
        # wrapper drift needs --replace-wrapper
        w = d / ".howl/bin/playwright-mcp.sh"
        w.write_text("# local edit\n")
        out, _ = run(d, apply=True)
        check(w.read_text() == "# local edit\n" and any("wrapper: differs" in l for l in out), "wrapper kept", out)
        run(d, apply=True, replace_wrapper=True)
        check(w.read_text() == (SKILL / "templates/playwright-mcp.sh").read_text(), "wrapper refreshed")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("self-check: ok (plan no-op, created, idempotent re-run, refresh keeps outside bytes + pitfalls, --running, "
          ".mcp.json merge/foreign/invalid, legacy move, unbalanced, wrapper drift)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--plan", action="store_true")
    g.add_argument("--apply", action="store_true")
    ap.add_argument("--running")
    ap.add_argument("--replace-wrapper", action="store_true")
    ap.add_argument("--replace-mcp", action="store_true")
    ap.add_argument("--move-legacy", action="store_true")
    ap.add_argument("--self-check", action="store_true")
    a = ap.parse_args()
    if a.self_check:
        return self_check()
    if a.dir:
        d = Path(a.dir)
    else:
        r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
        d = Path(r.stdout.strip() or ".")
    if not d.is_dir():
        _die(f"no such dir: {d}")
    running = None
    if a.running:
        if not Path(a.running).is_file():
            _die(f"--running: no such file {a.running}")
        running = Path(a.running).read_text(encoding="utf-8")
    out, rc = run(d.resolve(), a.apply, running, a.replace_wrapper, a.replace_mcp, a.move_legacy)
    print("\n".join(out))
    sys.exit(rc)


if __name__ == "__main__":
    main()
