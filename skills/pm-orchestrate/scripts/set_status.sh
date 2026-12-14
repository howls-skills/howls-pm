#!/usr/bin/env bash
# set_status.sh — flip only the status of a document (SKILL.md rule 2: SRS, design, plan).
#   set_status.sh <file> approved|done
# .html: <meta name="howl:status"> through howls-lib html-doc.mjs meta (lookup: HOWLS_LIB, <skills dir>/howls-lib/scripts,
# ~/.agents/skills/howls-lib/scripts, ~/.claude/skills/howls-lib/scripts); legacy .md: the status: line of the front matter.
#   set_status.sh --self-check
# Writes in place and keeps the previous file as <file>.bak; already at the value → no write.
# Prints "set_status: <file> <old> → <new>" or "set_status: <file> already <new>".
# Exit 0 done · 1 no status (front matter / howl meta) · 2 bad arguments, missing file or missing howls-lib.
set -euo pipefail

die() { echo "set_status.sh: $*" >&2; exit 2; }
here=$(cd "$(dirname "$0")" && pwd)
# path of a howls-lib script; exit 2 when the library is not installed
lib() {
  local c
  for c in "${HOWLS_LIB:-}" "$here/../../howls-lib/scripts" "$(cd "$here" && pwd -P)/../../howls-lib/scripts" \
    "$HOME/.agents/skills/howls-lib/scripts" "$HOME/.claude/skills/howls-lib/scripts"; do
    [ -n "$c" ] && [ -f "$c/$1" ] && { echo "$c/$1"; return; }
  done
  die "howls-lib $1 not found; install howls-lib or set HOWLS_LIB"
}
fm_status() { awk 'NR==1 && !/^---/ {exit} NR==1 {next} /^---/ {exit} /^status:/ {sub(/^status: */, ""); print; exit}' "$1"; }

run() {
  [ $# -eq 2 ] || die "usage: set_status.sh <file> approved|done"
  local f=$1 new=$2 old
  [ -f "$f" ] || die "no such file: $f"
  case "$new" in approved|done) ;; *) die "status must be approved or done, got '$new'" ;; esac
  case "$f" in
    *.html) local hd; hd=$(lib html-doc.mjs); old=$(node "$hd" meta get "$f" status 2>/dev/null || true) ;;
    *) old=$(fm_status "$f") ;;
  esac
  [ -n "$old" ] || { echo "set_status: FAIL $f has no status (front matter / howl meta)"; exit 1; }
  [ "$old" = "$new" ] && { echo "set_status: $f already $new"; return 0; }
  cp -p "$f" "$f.bak"
  case "$f" in *.html) node "$hd" meta set "$f" status "$new" >/dev/null; echo "set_status: $f $old → $new"; return 0 ;; esac
  awk -v new="$new" 'NR==1 {print; next} !end && /^---/ {end = 1} !end && !done && /^status:/ {print "status: " new; done = 1; next} {print}' "$f.bak" > "$f"
  echo "set_status: $f $old → $new"
}

self_check() {
  local d out
  d=$(mktemp -d); trap "rm -rf '$d'" EXIT
  printf -- '---\nsrs: x\nstatus: draft\n---\n# Plan\nstatus: draft stays in the body\n' > "$d/p.md"
  out=$(run "$d/p.md" approved)
  [ "$out" = "set_status: $d/p.md draft → approved" ] || { echo "fail: $out"; exit 1; }
  [ "$(sed -n 3p "$d/p.md")" = "status: approved" ] && grep -qx 'status: draft stays in the body' "$d/p.md" || { echo "fail body: $(cat "$d/p.md")"; exit 1; }
  grep -qx 'status: draft' "$d/p.md.bak" || { echo "fail: no .bak"; exit 1; }
  run "$d/p.md" approved | grep -q 'already approved' || { echo "fail: idempotent"; exit 1; }
  printf '# no front matter\nstatus: draft\n' > "$d/n.md"
  ( run "$d/n.md" done >/dev/null ) && { echo "fail: no front matter accepted"; exit 1; }
  ( run "$d/p.md" draft ) 2>/dev/null && { echo "fail: draft accepted"; exit 1; }
  lib html-doc.mjs >/dev/null
  printf '<!doctype html>\n<html><head>\n<meta name="howl:status" content="draft">\n</head><body><p>status: draft</p></body></html>\n' > "$d/s.html"
  out=$(run "$d/s.html" approved)
  [ "$out" = "set_status: $d/s.html draft → approved" ] || { echo "fail html: $out"; exit 1; }
  grep -q 'name="howl:status" content="approved"' "$d/s.html" && grep -q '<p>status: draft</p>' "$d/s.html" || { echo "fail html body: $(cat "$d/s.html")"; exit 1; }
  grep -q 'content="draft"' "$d/s.html.bak" || { echo "fail: no html .bak"; exit 1; }
  run "$d/s.html" approved | grep -q 'already approved' || { echo "fail: html idempotent"; exit 1; }
  printf '<html><head></head><body></body></html>\n' > "$d/n.html"
  ( run "$d/n.html" done >/dev/null ) && { echo "fail: html without status accepted"; exit 1; }
  echo "self-check: ok (front matter only, .bak, idempotent, no front matter, bad value, html meta + .bak + idempotent + missing)"
}

case "${1:-}" in
  --self-check) self_check ;;
  ''|-h|--help) sed -n '2,9p' "$0"; exit 2 ;;
  *) run "$@" ;;
esac
