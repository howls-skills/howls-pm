#!/usr/bin/env bash
# set_status.sh — flip only the status: line of a document's front matter (SKILL.md rule 2: SRS, design, plan).
#   set_status.sh <file> approved|done
#   set_status.sh --self-check
# Writes in place and keeps the previous file as <file>.bak; already at the value → no write.
# Prints "set_status: <file> <old> → <new>" or "set_status: <file> already <new>".
# Exit 0 done · 1 no status: in the front matter · 2 bad arguments or missing file.
set -euo pipefail

die() { echo "set_status.sh: $*" >&2; exit 2; }
fm_status() { awk 'NR==1 && !/^---/ {exit} NR==1 {next} /^---/ {exit} /^status:/ {sub(/^status: */, ""); print; exit}' "$1"; }

run() {
  [ $# -eq 2 ] || die "usage: set_status.sh <file> approved|done"
  local f=$1 new=$2 old
  [ -f "$f" ] || die "no such file: $f"
  case "$new" in approved|done) ;; *) die "status must be approved or done, got '$new'" ;; esac
  old=$(fm_status "$f")
  [ -n "$old" ] || { echo "set_status: FAIL $f has no status: in its front matter"; exit 1; }
  [ "$old" = "$new" ] && { echo "set_status: $f already $new"; return 0; }
  cp -p "$f" "$f.bak"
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
  echo "self-check: ok (front matter only, .bak, idempotent, no front matter, bad value)"
}

case "${1:-}" in
  --self-check) self_check ;;
  ''|-h|--help) sed -n '2,7p' "$0"; exit 2 ;;
  *) run "$@" ;;
esac
