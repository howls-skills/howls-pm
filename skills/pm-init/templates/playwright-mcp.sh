#!/usr/bin/env bash
# Playwright MCP on a persistent Chrome profile per project (installed by pm-init into .howl/bin/).
# Profile: $HOWL_PW_PROFILES (default ~/.howl/playwright-profiles)/<project>, or <project>-2, -3… when another
# session holds it. Login sessions survive between runs; the profile directory is never deleted.
# Known limit: every session that loads the server claims a profile at start, so parallel panes land on -2, -3…;
# pin one with HOWL_PW_PROFILE=<name>.
#   bash .howl/bin/playwright-mcp.sh [playwright-mcp args]   run the MCP server (stdio)
#   bash .howl/bin/playwright-mcp.sh --self-check            test the profile locking in a temp directory
set -u

# MCP hosts may start without the nvm PATH: fall back to the newest nvm npx.
npx=$(command -v npx || ls -d "$HOME"/.nvm/versions/node/*/bin/npx 2>/dev/null | sort -V | tail -1)

alive() { [ -n "${1:-}" ] && kill -0 "$1" 2>/dev/null; }

# project → $HOWL_PW_PROFILE, else the main repo's basename (same from <ROOT>, <ROOT>/.howl and a worktree under
# <ROOT>/.howl/.wt/), else basename of $PWD outside git.
project() {
  local common
  [ -n "${HOWL_PW_PROFILE:-}" ] && { echo "$HOWL_PW_PROFILE"; return; }
  common=$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null) || { basename "$PWD"; return; }
  basename "${common%/.git}"
}

# claim <base> <name> → prints the first free profile dir, locked by this wrapper's pid.
# ponytail: two sessions starting in the same instant can both pass the stale-lock check (pid written just after
# mkdir); mkdir stays atomic so at worst one picks -2. Add flock if that ever bites.
claim() {
  local i=1 dir pid
  while :; do
    dir=$1/$2; [ "$i" -gt 1 ] && dir=$1/$2-$i
    mkdir -p "$dir"
    pid=$(readlink "$dir/SingletonLock" 2>/dev/null); pid=${pid##*-}   # Chrome: "<hostname>-<pid>"
    if ! alive "$pid"; then
      if mkdir "$dir/.howl-lock" 2>/dev/null; then echo $$ >"$dir/.howl-lock/pid"; echo "$dir"; return; fi
      alive "$(cat "$dir/.howl-lock/pid" 2>/dev/null)" || { rm -rf "$dir/.howl-lock"; continue; }
    fi
    i=$((i + 1))
  done
}

self_check() {
  local dir dead   # base stays global for the EXIT trap
  base=$(mktemp -d) && trap 'rm -rf "$base"' EXIT
  mkdir -p "$base/p/.howl-lock" && echo $$ >"$base/p/.howl-lock/pid"            # live lock
  dir=$(claim "$base" p) && [ "$dir" = "$base/p-2" ] || { echo "fail: live lock → $dir"; exit 1; }
  rm -rf "$base/p-2/.howl-lock"
  sleep 0 & dead=$!; wait "$dead"
  echo "$dead" >"$base/p/.howl-lock/pid"                                        # stale lock
  dir=$(claim "$base" p) && [ "$dir" = "$base/p" ] || { echo "fail: stale lock → $dir"; exit 1; }
  rm -rf "$base/p/.howl-lock" && ln -s "host-$$" "$base/p/SingletonLock"        # Chrome holds it
  dir=$(claim "$base" p) && [ "$dir" = "$base/p-2" ] || { echo "fail: SingletonLock → $dir"; exit 1; }
  [ -d "$base/p" ] && [ -d "$base/p-2" ] || { echo "fail: profile dir removed"; exit 1; }
  git init -q "$base/repo" \
    && git -C "$base/repo" -c user.name=t -c user.email=t@t -c commit.gpgsign=false commit -q --allow-empty -m init \
    && git -C "$base/repo" worktree add -q "$base/repo/.howl/.wt/w" 2>/dev/null || { echo "fail: git setup"; exit 1; }
  for d in "$base/repo" "$base/repo/.howl" "$base/repo/.howl/.wt/w"; do
    [ "$(cd "$d" && project)" = repo ] || { echo "fail: project in $d → $(cd "$d" && project)"; exit 1; }
  done
  [ "$(cd "$base/repo" && HOWL_PW_PROFILE=pin project)" = pin ] || { echo "fail: HOWL_PW_PROFILE ignored"; exit 1; }
  mkdir "$base/plain" && [ "$(cd "$base/plain" && GIT_CEILING_DIRECTORIES=$base project)" = plain ] \
    || { echo "fail: non-git dir"; exit 1; }
  echo "self-check: ok (live lock → -2, stale lock reclaimed, SingletonLock busy, profiles kept, project name stable)"
}

[ "${1:-}" = "--self-check" ] && { self_check; exit; }

[ -n "$npx" ] || { echo "playwright-mcp: npx not found" >&2; exit 1; }
dir=$(claim "${HOWL_PW_PROFILES:-$HOME/.howl/playwright-profiles}" "$(project)") || exit 1
"$npx" -y @playwright/mcp@latest --browser chrome --user-data-dir "$dir" "$@" <&0 &   # <&0: keep stdin for stdio
child=$!
trap 'kill "$child" 2>/dev/null; rm -rf "$dir/.howl-lock"' EXIT   # lock only, never the profile
trap 'exit 143' TERM INT HUP
wait "$child"
