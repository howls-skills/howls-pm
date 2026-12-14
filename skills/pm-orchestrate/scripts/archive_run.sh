#!/usr/bin/env bash
# archive_run.sh — archive a closed pm-orchestrate ledger (references/run-state.md § Archive).
#   archive_run.sh <slug> [--root DIR] [--intent "<one line>"] [--apply]
#     default : prints the three changes (read-only)
#     --apply : header step: done · finished: · next: none · updated: ; moves .howl/pm/runs/<slug>.md (+ <slug>/)
#               to .howl/pm/runs/done/ (git mv when tracked); inserts the line at the top of done/INDEX.md
#     intent  : --intent, else the plan's **Goal** line (.howl/pm/plans/<slug>.md)
#   archive_run.sh --self-check
# Exit: 0 archived / dry-run / already archived · 1 target exists · 2 bad arguments or no ledger.
set -euo pipefail

die() { echo "archive_run.sh: $*" >&2; exit 2; }

# a ledger: "# Run…" / "# Ledger…" heading, or front matter with slug: (older ledgers); else a side file
is_ledger() { grep -qE '^# (Run|Ledger)([: ]|$)' "$1" || [ -n "$(awk 'NR==1 && !/^---/ {exit} NR==1 {next} /^---/ {exit} /^slug:/ {print; exit}' "$1")" ]; }
is_tracked() { git -C "$1" ls-files --error-unmatch -- "$2" >/dev/null 2>&1; }

run() {
  local slug="" root="." intent="" apply=0
  while [ $# -gt 0 ]; do
    case "$1" in
      --root) root=${2:?--root DIR}; shift 2 ;;
      --intent) intent=${2:?--intent TEXT}; shift 2 ;;
      --apply) apply=1; shift ;;
      -*) die "unknown flag: $1" ;;
      *) [ -z "$slug" ] || die "one slug only"; slug=$1; shift ;;
    esac
  done
  case "$slug" in ''|*[!a-z0-9-]*) die "usage: archive_run.sh <kebab-slug> [--root DIR] [--intent TEXT] [--apply]" ;; esac
  local runs="$root/.howl/pm/runs" led done_dir
  led="$runs/$slug.md"; done_dir="$runs/done"
  if [ ! -f "$led" ]; then
    [ -f "$done_dir/$slug.md" ] && { echo "archive: $slug already archived ($done_dir/$slug.md)"; return 0; }
    die "no ledger $led"
  fi
  is_ledger "$led" || die "$led is a side file, not a ledger (no '# Run' heading, no front matter slug:)"
  if [ -e "$done_dir/$slug.md" ] || [ -e "$done_dir/$slug" ]; then
    echo "archive: FAIL $done_dir/$slug already exists"; exit 1
  fi
  local now day size tasks line hasfin=0 how=mv
  now=$(date '+%Y-%m-%d %H:%M'); day=${now%% *}
  size=$(sed -n '1s/^# Run:[^·]*· *\([^ ·]*\).*/\1/p' "$led")
  [ -n "$size" ] || size=$(sed -n '/^## /q;s/^size: *//p' "$led" | head -1)
  tasks=$(grep -c '^- task ' "$led" || true)
  [ -n "$intent" ] || intent=$(sed -n 's/^\*\*Goal\*\*: *//p' "$root/.howl/pm/plans/$slug.md" 2>/dev/null | head -1)
  [ -n "$intent" ] || die "no intent: pass --intent or write **Goal** in .howl/pm/plans/$slug.md"
  line="- $day · $slug · ${size:-?} · $tasks tasks · $intent"
  is_tracked "$root" ".howl/pm/runs/$slug.md" && how="git mv"
  if [ "$apply" = 0 ]; then
    echo "header: step: done · finished: $now · next: none · updated: $now · archive_run.sh"
    echo "move: $led → $done_dir/$slug.md ($how)$([ -d "$runs/$slug" ] && echo " + $runs/$slug/")"
    echo "index: $line"
    echo "archive: dry-run $slug (re-run with --apply)"
    return 0
  fi
  grep -q '^finished:' "$led" && hasfin=1
  awk -v now="$now" -v hasfin="$hasfin" '
    /^## / { body = 1 }
    !body && /^step:/     { print "step: done"; next }
    !body && /^finished:/ { print "finished: " now; next }
    !body && /^next:/     { print "next: none"; next }
    !body && /^updated:/  { print "updated: " now " · archive_run.sh"; next }
    { print }
    !body && /^started:/ && hasfin == 0 { print "finished: " now }
  ' "$led" > "$led.tmp" && mv "$led.tmp" "$led"
  mkdir -p "$done_dir"
  if [ "$how" = "git mv" ]; then git -C "$root" mv ".howl/pm/runs/$slug.md" ".howl/pm/runs/done/$slug.md"; else mv "$led" "$done_dir/$slug.md"; fi
  if [ -d "$runs/$slug" ]; then
    if [ -n "$(git -C "$root" ls-files -- ".howl/pm/runs/$slug" 2>/dev/null)" ]; then
      git -C "$root" mv ".howl/pm/runs/$slug" ".howl/pm/runs/done/$slug"
    else
      mv "$runs/$slug" "$done_dir/$slug"
    fi
  fi
  { echo "$line"; [ -f "$done_dir/INDEX.md" ] && cat "$done_dir/INDEX.md"; } > "$done_dir/INDEX.md.tmp"
  mv "$done_dir/INDEX.md.tmp" "$done_dir/INDEX.md"
  echo "index: $line"
  echo "archive: $slug → $done_dir/$slug.md ($how)"
}

self_check() {
  local d out
  d=$(mktemp -d); trap "rm -rf '$d'" EXIT
  mkdir -p "$d/.howl/pm/runs/inv/notes" "$d/.howl/pm/plans" "$d/.howl/pm/runs/done"
  printf '# Run: inv · M · full\nstarted: 2026-01-01 10:00 · part: none\nbaseline_commit: abc\nstep: 6 release\ntask: 2 of 2\nnext: archive\nupdated: x\n\n## Tasks\n- task 1 · done · FR-1\n- task 2 · done · FR-2\n\n## Handoff\n- next: keep me\n' > "$d/.howl/pm/runs/inv.md"
  echo ctx > "$d/.howl/pm/runs/inv/notes/context.md"
  printf -- '---\nstatus: done\n---\n**Goal**: Approve invoices in one click.\n' > "$d/.howl/pm/plans/inv.md"
  printf -- '- 2025-12-31 · old · S · 1 tasks · older run\n' > "$d/.howl/pm/runs/done/INDEX.md"
  git -C "$d" init -q && git -C "$d" add .howl/pm/runs/inv.md
  out=$(run inv --root "$d")
  echo "$out" | grep -q '^archive: dry-run inv' || { echo "fail dry-run: $out"; exit 1; }
  [ -f "$d/.howl/pm/runs/inv.md" ] || { echo "fail: dry-run moved the ledger"; exit 1; }
  run inv --root "$d" --apply >/dev/null
  local led="$d/.howl/pm/runs/done/inv.md"
  [ -f "$led" ] && [ ! -e "$d/.howl/pm/runs/inv.md" ] && [ -f "$d/.howl/pm/runs/done/inv/notes/context.md" ] || { echo "fail move"; exit 1; }
  grep -qx 'step: done' "$led" && grep -qx 'next: none' "$led" && grep -q '^finished: 20' "$led" || { echo "fail header: $(cat "$led")"; exit 1; }
  [ "$(sed -n 3p "$led" | cut -c1-9)" = "finished:" ] || { echo "fail: finished not after started"; exit 1; }
  grep -qx -- '- next: keep me' "$led" || { echo "fail: body changed"; exit 1; }
  [ "$(git -C "$d" ls-files .howl)" = ".howl/pm/runs/done/inv.md" ] || { echo "fail: not git mv"; exit 1; }
  head -1 "$d/.howl/pm/runs/done/INDEX.md" | grep -q ' · inv · M · 2 tasks · Approve invoices in one click.$' || { echo "fail index: $(head -1 "$d/.howl/pm/runs/done/INDEX.md")"; exit 1; }
  [ "$(wc -l < "$d/.howl/pm/runs/done/INDEX.md" | tr -d ' ')" = 2 ] || { echo "fail: index lines"; exit 1; }
  run inv --root "$d" | grep -q 'already archived' || { echo "fail: second run"; exit 1; }
  ( run nope --root "$d" ) 2>/dev/null && { echo "fail: missing ledger accepted"; exit 1; }
  echo "self-check: ok (dry-run, header, git mv + side dir, INDEX top line, idempotent, missing ledger)"
}

case "${1:-}" in
  --self-check) self_check ;;
  ''|-h|--help) sed -n '2,9p' "$0"; exit 2 ;;
  *) run "$@" ;;
esac
