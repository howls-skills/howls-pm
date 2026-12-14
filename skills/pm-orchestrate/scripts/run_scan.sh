#!/usr/bin/env bash
# run_scan.sh — step 0.2 of the flow (references/flow.md § Step 0 item 2), read-only.
#   run_scan.sh [--root DIR]
#   run_scan.sh --self-check
# One line per finding, then the summary line:
#   ledger: <slug> · step <step> · next <next>        open ledger → resume ritual (resume_check.sh <slug>)
#   side-file: <path>                                 .md in .howl/pm/runs/ that is no ledger → move into runs/<slug>/
#                                                     (ledger = "# Run…"/"# Ledger…" heading or front matter slug:)
#   draft: <slug> · <path>                            status: draft document with no ledger → reuse, go to Gate 1
#                                                     (SRS/design .html via howls-lib html-doc.mjs meta, legacy .md; plans .md)
#   deferred: <title> · part <n of m> · <plan>        deferred.md entry whose plan Parts row is still todo
#   run_scan: ledgers n · side-files n · drafts n · deferred parts n
# Exit 0 (a scan), 2 bad arguments or an .html document and no howls-lib (HOWLS_LIB, <skills dir>/howls-lib/scripts,
# ~/.agents/skills/howls-lib/scripts, ~/.claude/skills/howls-lib/scripts).
set -euo pipefail

die() { echo "run_scan.sh: $*" >&2; exit 2; }
hdr() { sed -n "/^## /q;s/^$1: *//p" "$2" | head -1; }
# a ledger: "# Run…" / "# Ledger…" heading, or front matter with slug: (older ledgers); else a side file
is_ledger() { grep -qE '^# (Run|Ledger)([: ]|$)' "$1" || [ -n "$(awk 'NR==1 && !/^---/ {exit} NR==1 {next} /^---/ {exit} /^slug:/ {print; exit}' "$1")" ]; }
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
fm_status() { awk 'NR==1 && !/^---/ {exit} NR==1 {next} /^---/ {exit} /^status:/ {sub(/^status: */, ""); print; exit}' "$1" 2>/dev/null; }

run() {
  local root="." f slug n_led=0 n_side=0 n_draft=0 n_def=0
  while [ $# -gt 0 ]; do
    case "$1" in
      --root) root=${2:?--root DIR}; shift 2 ;;
      *) die "unknown argument: $1" ;;
    esac
  done
  local runs="$root/.howl/pm/runs"
  for f in "$runs"/*.md; do
    [ -f "$f" ] || continue
    slug=$(basename "$f" .md)
    if is_ledger "$f"; then
      echo "ledger: $slug · step $(hdr step "$f") · next $(hdr next "$f")"; n_led=$((n_led + 1))
    else
      echo "side-file: ${f#$root/}"; n_side=$((n_side + 1))
    fi
  done
  local docs=("$root"/.howl/ba/srs/*.html "$root"/.howl/ba/srs/*.md "$root"/.howl/ba/design/*.html "$root"/.howl/ba/design/*.md \
    "$root"/.howl/pm/plans/*.md) hd="" st
  for f in "${docs[@]}"; do
    [ -f "$f" ] || continue
    slug=$(basename "$f"); slug=${slug%.*}
    [ -f "$runs/$slug.md" ] && continue
    case "$f" in
      *.html) [ -n "$hd" ] || hd=$(lib html-doc.mjs); st=$(node "$hd" meta get "$f" status 2>/dev/null || true) ;;
      *) st=$(fm_status "$f") ;;
    esac
    [ "$st" = draft ] && { echo "draft: $slug · ${f#$root/}"; n_draft=$((n_draft + 1)); }
  done
  local def="$root/.howl/pm/deferred.md"
  if [ -f "$def" ]; then
    # entry title<TAB>part<TAB>plan for entries carrying part: and plan:
    while IFS='	' read -r title part plan; do
      local pn=${part%% *} st
      st=$(awk -v n="$pn" '/^## Parts/ {f = 1; next} /^## / {f = 0}
        f && /^\|/ { split($0, c, "|"); gsub(/ /, "", c[2]); if (c[2] == n) { s = c[4]; gsub(/^ +| +$/, "", s); print s; exit } }' \
        "$root/$plan" 2>/dev/null)
      case "$st" in todo*) echo "deferred: $title · part $part · $plan"; n_def=$((n_def + 1)) ;; esac
    done < <(awk '/^## / {emit(); t = substr($0, 4); p = ""; pl = ""; next}
      /^- part:/ {p = $0; sub(/^- part: */, "", p)} /^- plan:/ {pl = $0; sub(/^- plan: */, "", pl); sub(/ .*/, "", pl)}
      function emit() { if (t != "" && p != "" && pl != "") printf "%s\t%s\t%s\n", t, p, pl }
      END {emit()}' "$def")
  fi
  echo "run_scan: ledgers $n_led · side-files $n_side · drafts $n_draft · deferred parts $n_def"
}

self_check() {
  local d out
  d=$(mktemp -d); trap "rm -rf '$d'" EXIT
  mkdir -p "$d/.howl/pm/runs/done" "$d/.howl/pm/plans" "$d/.howl/ba/srs" "$d/.howl/ba/design"
  printf '# Run: inv · M · full\nstep: 3 build\nnext: dispatch task 2\n\n## Tasks\nstep: 9 not header\n' > "$d/.howl/pm/runs/inv.md"
  printf '# Run: old · S · short\nstep: done\n' > "$d/.howl/pm/runs/done/old.md"
  echo 'notes' > "$d/.howl/pm/runs/context.md"
  printf -- '---\nslug: legacy\nstep: 3\n---\n# Run ledger: legacy\nnext: go on\n' > "$d/.howl/pm/runs/legacy.md"
  printf -- '---\nstatus: draft\n---\n' > "$d/.howl/ba/srs/pay.md"
  printf -- '---\nstatus: draft\n---\n' > "$d/.howl/ba/srs/inv.md"
  printf -- '---\nstatus: approved\n---\n' > "$d/.howl/ba/design/ok.md"
  lib html-doc.mjs >/dev/null
  printf '<html><head>\n<meta name="howl:status" content="draft">\n</head><body></body></html>\n' > "$d/.howl/ba/srs/web.html"
  printf '<html><head>\n<meta name="howl:status" content="approved">\n</head><body><p>status: draft</p></body></html>\n' > "$d/.howl/ba/design/web.html"
  printf '<html><head>\n<meta name="howl:status" content="draft">\n</head></html>\n' > "$d/.howl/ba/design/inv.html"
  printf -- '---\nstatus: done\n---\n## Parts\n| Part | Tasks | Status | Ledger |\n| --- | --- | --- | --- |\n| 1 | T-01 | done 2026-01-02 | `big` |\n| 2 | T-02 | todo | `big-p2` |\n| 3 | T-03 | doing | `big-p3` |\n' > "$d/.howl/pm/plans/big.md"
  printf '## big part 2\n- source: big\n- part: 2 of 3\n- plan: .howl/pm/plans/big.md\n- summary: x.\n\n## big part 3\n- part: 3 of 3\n- plan: .howl/pm/plans/big.md\n\n## idea\n- summary: no part.\n' > "$d/.howl/pm/deferred.md"
  out=$(run --root "$d")
  local want="side-file: .howl/pm/runs/context.md
ledger: inv · step 3 build · next dispatch task 2
ledger: legacy · step 3 · next go on
draft: web · .howl/ba/srs/web.html
draft: pay · .howl/ba/srs/pay.md
deferred: big part 2 · part 2 of 3 · .howl/pm/plans/big.md
run_scan: ledgers 2 · side-files 1 · drafts 2 · deferred parts 1"
  [ "$out" = "$want" ] || { printf 'fail:\n%s\nwant:\n%s\n' "$out" "$want"; exit 1; }
  [ "$(run --root "$d/none")" = "run_scan: ledgers 0 · side-files 0 · drafts 0 · deferred parts 0" ] || { echo "fail: empty root"; exit 1; }
  echo "self-check: ok (ledger header only, side file, draft without ledger (.html meta, legacy .md), deferred todo part; empty root)"
}

case "${1:-}" in
  --self-check) self_check ;;
  -h|--help) sed -n '2,14p' "$0"; exit 2 ;;
  *) run "$@" ;;
esac
