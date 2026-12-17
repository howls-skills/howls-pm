#!/usr/bin/env bash
# resume_check.sh — steps 1–3 of the resume ritual (references/run-state.md § Resume ritual), read-only.
#   resume_check.sh <slug> [--root DIR]
#   resume_check.sh --self-check
# Prints the ledger header (step, task, next, baseline), the tree state, the commits landed since baseline_commit,
# the first task not done, each artifact found with the step it implies, then one of:
#   resume: ok — ledger step <n> ≥ artifacts <a>                                         (exit 0)
#   resume: ledger corrected from <old> to <a> — fix step:, task:, next: and add this line to ## Evidence   (exit 1)
#   resume: closed — step: done, never archived → archive_run.sh <slug> --apply           (exit 1)
# Exit 2: bad arguments or no ledger.
set -euo pipefail

die() { echo "resume_check.sh: $*" >&2; exit 2; }

# header key of the ledger (lines before the first "## ")
hdr() { sed -n "/^## /q;s/^$1: *//p" "$2" | head -1; }
# status: of a file's front matter
fm_status() { awk 'NR==1 && !/^---/ {exit} NR==1 {next} /^---/ {exit} /^status:/ {sub(/^status: */, ""); print; exit}' "$1" 2>/dev/null; }
# lines of a "## <name>" section
section() { awk -v s="## $1" '$0 == s {f = 1; next} /^## / {f = 0} f' "$2"; }

run() {
  local slug="" root="."
  while [ $# -gt 0 ]; do
    case "$1" in
      --root) root=${2:?--root DIR}; shift 2 ;;
      -*) die "unknown flag: $1" ;;
      *) slug=$1; shift ;;
    esac
  done
  [ -n "$slug" ] || die "usage: resume_check.sh <slug> [--root DIR]"
  local led="$root/.howl/pm/runs/$slug.md"
  [ -f "$led" ] || die "no ledger $led"
  local step task next base step_n art=0 f st landed dirty first
  step=$(hdr step "$led"); task=$(hdr task "$led"); next=$(hdr next "$led"); base=$(hdr baseline_commit "$led"); base=${base%% *}
  echo "ledger: step $step · task $task · baseline ${base:-none}"
  echo "next: $next"
  if git -C "$root" rev-parse --git-dir >/dev/null 2>&1; then
    dirty=$(git -C "$root" status --short | wc -l | tr -d ' ')
    echo "tree: $([ "$dirty" = 0 ] && echo clean || echo "dirty ($dirty paths)")"
    if [ -n "$base" ] && git -C "$root" rev-parse -q --verify "$base^{commit}" >/dev/null; then
      landed=$(git -C "$root" log --oneline "$base..HEAD")
      echo "landed since $base: $(printf '%s' "$landed" | grep -c . || true) commits"
      [ -z "$landed" ] || printf '%s\n' "$landed" | head -10 | sed 's/^/  /'
    else
      echo "landed: baseline_commit unknown"
    fi
  fi
  first=$(grep '^- task ' "$led" | grep -v '^- task [^·]*· done' | head -1 || true)
  echo "first not done: ${first:-none}"
  case "$step" in done*)
    echo "resume: closed — step: done, never archived → archive_run.sh $slug --apply"; exit 1 ;;
  esac
  step_n=${step%% *}
  case "$step_n" in ''|*[!0-9]*) die "ledger step: '$step' is not a number or done" ;; esac

  hit() { echo "artifact: $2 → step ≥ $1"; [ "$1" -le "$art" ] || art=$1; }
  for f in "$root"/.howl/ba/srs/"$slug".{html,md} "$root"/.howl/ba/design/"$slug".{html,md}; do
    [ -f "$f" ] && hit 1 "${f#$root/}"
  done
  st=$(fm_status "$root/.howl/pm/plans/$slug.md")
  case "$st" in approved|in-progress|done) hit 3 ".howl/pm/plans/$slug.md status: $st" ;; esac
  grep -q '^- task [^·]*· done' "$led" && hit 3 "task line done"
  for f in "$root"/.howl/tester/batches/bug-*.md; do
    [ -f "$f" ] || continue
    grep -qE "^# Bug batch bug-[0-9]+ *[—-]+ *$slug( |$)|feature: *$slug( |·|$)" "$f" && hit 4 "${f#$root/}"
  done
  section Rulings "$led" | grep -qi 'gate 2' && hit 6 "Gate 2 answer in ## Rulings"
  for f in $(grep -oE '[^ `()]*Report_[^ `()]*\.(html|md)' "$led" || true); do
    [ -f "$root/$f" ] || [ -f "$f" ] && hit 6 "tester report $f"
  done
  case "$(hdr changelog "$led")" in ''|pending*) ;; *) hit 5 "changelog: $(hdr changelog "$led")" ;; esac
  if [ "$step_n" -lt "$art" ]; then
    echo "resume: ledger corrected from $step to $art — fix step:, task:, next: and add this line to ## Evidence"
    exit 1
  fi
  echo "resume: ok — ledger step $step_n ≥ artifacts $art"
}

self_check() {
  local d out
  d=$(mktemp -d); trap "rm -rf '$d'" EXIT
  mkdir -p "$d/.howl/pm/runs" "$d/.howl/pm/plans" "$d/.howl/ba/srs" "$d/.howl/tester/batches"
  git -C "$d" init -q && git -C "$d" -c user.email=t@t -c user.name=t commit -q --allow-empty -m base
  local base; base=$(git -C "$d" rev-parse --short HEAD)
  git -C "$d" -c user.email=t@t -c user.name=t commit -q --allow-empty -m "task 1"
  printf '# Run: inv · M · full\nbaseline_commit: %s\nstep: 2 gate1\ntask: 1 of 2\nnext: open Gate 1\nchangelog: pending\n\n## Tasks\n- task 1 · done · FR-1\n- task 2 · todo · FR-2\n\n## Rulings\n' "$base" > "$d/.howl/pm/runs/inv.md"
  echo x > "$d/.howl/ba/srs/inv.html"
  printf -- '---\nstatus: approved\n---\n' > "$d/.howl/pm/plans/inv.md"
  printf '# Bug batch bug-01 — other\n' > "$d/.howl/tester/batches/bug-01.md"
  out=$(run inv --root "$d") && { echo "fail: mismatch not flagged: $out"; exit 1; }
  echo "$out" | grep -q '^resume: ledger corrected from 2 gate1 to 3' || { echo "fail mismatch: $out"; exit 1; }
  echo "$out" | grep -q '^artifact: .howl/ba/srs/inv.html → step ≥ 1' || { echo "fail html srs: $out"; exit 1; }
  echo "$out" | grep -q '^landed since .*: 1 commits' && echo "$out" | grep -q '^first not done: - task 2 · todo' || { echo "fail git/task: $out"; exit 1; }
  printf '# Bug batch bug-02 — inv\n' > "$d/.howl/tester/batches/bug-02.md"
  sed -i.b 's/^step: .*/step: 4 fix/' "$d/.howl/pm/runs/inv.md"
  out=$(run inv --root "$d") || { echo "fail ok case: $out"; exit 1; }
  echo "$out" | grep -q '^resume: ok — ledger step 4 ≥ artifacts 4' || { echo "fail ok: $out"; exit 1; }
  sed -i.b 's/^changelog: .*/changelog: 2 bullets · check ok/' "$d/.howl/pm/runs/inv.md"
  out=$(run inv --root "$d") && { echo "fail: docs pass ignored"; exit 1; }
  echo "$out" | grep -q 'corrected from 4 fix to 5' || { echo "fail docs pass: $out"; exit 1; }
  mkdir -p "$d/.howl/tester" && echo x > "$d/.howl/tester/Report_inv.html"
  printf -- '- report: `.howl/tester/Report_inv.html`\n' >> "$d/.howl/pm/runs/inv.md"
  out=$(run inv --root "$d") && { echo "fail: html tester report ignored"; exit 1; }
  echo "$out" | grep -q '^artifact: tester report .howl/tester/Report_inv.html → step ≥ 6' || { echo "fail report: $out"; exit 1; }
  printf -- '- Ruling: Gate 2 accepted by the user\n' >> "$d/.howl/pm/runs/inv.md"
  out=$(run inv --root "$d") && { echo "fail: Gate 2 ruling ignored"; exit 1; }
  echo "$out" | grep -q 'corrected from 4 fix to 6' || { echo "fail gate2: $out"; exit 1; }
  sed -i.b 's/^step: .*/step: done/' "$d/.howl/pm/runs/inv.md"
  out=$(run inv --root "$d") && { echo "fail: closed ledger ok"; exit 1; }
  echo "$out" | grep -q '^resume: closed' || { echo "fail closed: $out"; exit 1; }
  ( run nope --root "$d" ) 2>/dev/null && { echo "fail: missing ledger accepted"; exit 1; }
  echo "self-check: ok (mismatch 2→3, .html SRS, ok at 4 with this run's bug batch only, changelog: → 5, .html tester report → 6, Gate 2 ruling → 6, closed, missing)"
}

case "${1:-}" in
  --self-check) self_check ;;
  ''|-h|--help) sed -n '2,10p' "$0"; exit 2 ;;
  *) run "$@" ;;
esac
