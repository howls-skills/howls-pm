#!/usr/bin/env bash
# Playwright MCP on a persistent Chrome profile per project (installed by pm-init into .howl/bin/).
# Profile: $HOWL_PW_PROFILES (default ~/.howl/playwright-profiles)/<project>, or <project>-2, -3… when another
# session holds it. Login sessions survive between runs; the profile directory is never deleted.
#   bash .howl/bin/playwright-mcp.sh [playwright-mcp args]   run the MCP server (stdio)
#   bash .howl/bin/playwright-mcp.sh --self-check            test the profile locking in a temp directory
set -u

alive() { [ -n "${1:-}" ] && kill -0 "$1" 2>/dev/null; }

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
  # MCP hosts may start without the nvm PATH: fall back to the newest nvm npx.
npx=$(command -v npx || ls -d "$HOME"/.nvm/versions/node/*/bin/npx 2>/dev/null | sort -V | tail -1)
[ -n "$npx" ] || { echo "playwright-mcp: npx not found" >&2; exit 1; }
dir=$(claim "$base" p) && [ "$dir" = "$base/p-2" ] || { echo "fail: live lock → $dir"; exit 1; }
  rm -rf "$base/p-2/.howl-lock"
  sleep 0 & dead=$!; wait "$dead"
  echo "$dead" >"$base/p/.howl-lock/pid"                                        # stale lock
  dir=$(claim "$base" p) && [ "$dir" = "$base/p" ] || { echo "fail: stale lock → $dir"; exit 1; }
  rm -rf "$base/p/.howl-lock" && ln -s "host-$$" "$base/p/SingletonLock"        # Chrome holds it
  dir=$(claim "$base" p) && [ "$dir" = "$base/p-2" ] || { echo "fail: SingletonLock → $dir"; exit 1; }
  [ -d "$base/p" ] && [ -d "$base/p-2" ] || { echo "fail: profile dir removed"; exit 1; }
  echo "self-check: ok (live lock → -2, stale lock reclaimed, SingletonLock busy, profiles kept)"
}

[ "${1:-}" = "--self-check" ] && { self_check; exit; }

dir=$(claim "${HOWL_PW_PROFILES:-$HOME/.howl/playwright-profiles}" "$(basename "$PWD")") || exit 1
"$npx" -y @playwright/mcp@latest --browser chrome --user-data-dir "$dir" "$@" <&0 &   # <&0: keep stdin for stdio
child=$!
trap 'kill "$child" 2>/dev/null; rm -rf "$dir/.howl-lock"' EXIT   # lock only, never the profile
trap 'exit 143' TERM INT HUP
wait "$child"
