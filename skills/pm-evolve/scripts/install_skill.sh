#!/usr/bin/env bash
# install_skill.sh — pm-evolve §5 Install: copy an approved draft into the project and evolve its member cases.
#   install_skill.sh <name> [--root DIR] [--force] [--apply]
#   install_skill.sh --self-check
# Draft:   <root>/.howl/<role>/evolve/<name>/SKILL.md   (<role> = first segment of <name>)
# Install: <root>/.agents/skills/<name>/ + symlink <root>/.claude/skills/<name> -> ../../.agents/skills/<name>
# Members: ids in the draft's "## Cases" table → .howl/pm/study/cases/<id>.md gets status: evolved and
#          source += "skill <name>" (frontmatter only). No "## Cases" (--from brief) → no case is touched.
# Without --apply prints the plan only. Refuses an installed name unless --force.
# Exit 0 ok · 1 refused (exists, missing draft, name mismatch) · 2 bad args. Last line: "evolve: ...".
set -euo pipefail

usage() { sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'; }
fail() { echo "install_skill: $1" >&2; exit "${2:-1}"; }

# member ids: first cell of "## Cases" table rows that name an existing case
members() {
  local draft=$1 cases=$2 id
  awk '/^## /{on=($0=="## Cases")} on && /^\|/' "$draft" | sed 's/^|[[:space:]]*//; s/[[:space:]]*|.*//' |
    while IFS= read -r id; do
      # chỉ id dạng slug; không theo symlink — chặn đường dẫn thoát khỏi $cases
      [[ "$id" =~ ^[a-z0-9]+(-[a-z0-9]+)+$ ]] || continue
      [ -f "$cases/$id.md" ] && [ ! -L "$cases/$id.md" ] && echo "$id"
    done
  return 0
}

# evolve_case <file> <name>: status → evolved, source += skill <name>, frontmatter only, idempotent
evolve_case() {
  local f=$1 name=$2 tmp
  tmp=$(mktemp)
  awk -v s="skill $name" '
    NR==1 && $0=="---" {fm=1; print; next}
    fm && $0=="---" {fm=0; print; next}
    fm && /^status:/ {print "status: evolved"; next}
    fm && /^source:/ && index($0, s)==0 {
      if ($0 ~ /\]$/) { sub(/\]$/, (($0 ~ /\[\]$/) ? "" : ", ") s "]") } else { $0 = $0 " [" s "]" }
    }
    {print}' "$f" >"$tmp" && cat "$tmp" >"$f"
  rm -f "$tmp"
}

install() {
  local name=$1 root=$2 force=$3 apply=$4 role draft dst link cases ids n
  case "$name" in *-x-*) ;; *) fail "$name is not <core>-x-<slug> or <role>-x-<slug>" 2 ;; esac
  role=${name%%-*}
  case "$role" in pm|ba|dev|tester|devops) ;; *) fail "role '$role' is not pm|ba|dev|tester|devops" 2 ;; esac
  draft="$root/.howl/$role/evolve/$name"
  dst="$root/.agents/skills/$name"; link="$root/.claude/skills/$name"; cases="$root/.howl/pm/study/cases"
  [ -f "$draft/SKILL.md" ] || fail "no draft $draft/SKILL.md"
  grep -qx "name: $name" "$draft/SKILL.md" || fail "frontmatter name in $draft/SKILL.md is not $name"
  if [ -e "$dst" ] || [ -L "$link" ] || [ -e "$link" ]; then
    [ "$force" = 1 ] || fail "$name already installed ($dst or $link exists) — rerun with --force only if the user said so"
  fi
  ids=$(members "$draft/SKILL.md" "$cases")
  n=$(printf '%s' "$ids" | grep -c . || true)
  echo "copy    .howl/$role/evolve/$name/ -> .agents/skills/$name/"
  echo "link    .claude/skills/$name -> ../../.agents/skills/$name"
  while IFS= read -r id; do [ -n "$id" ] && echo "case    $id: status evolved, source += skill $name"; done <<<"$ids"
  if [ "$apply" = 1 ]; then
    rm -rf "$dst"; mkdir -p "$root/.agents/skills" "$root/.claude/skills"
    cp -R "$draft" "$dst"
    rm -f "$link"; ln -s "../../.agents/skills/$name" "$link"
    while IFS= read -r id; do [ -n "$id" ] && evolve_case "$cases/$id.md" "$name"; done <<<"$ids"
    [ "$n" = 0 ] && echo "evolve: installed $name (brief)" || echo "evolve: installed $name ($n cases)"
  else
    echo "evolve: plan for $name ($n cases) — rerun with --apply after [Y]es"
  fi
}

self_check() {
  local r out
  t=$(mktemp -d); trap 'rm -rf "$t"' EXIT   # t global for the EXIT trap
  r="$t/p"; mkdir -p "$r/.howl/dev/evolve/dev-x-a" "$r/.howl/pm/study/cases"
  printf -- '---\nname: dev-x-a\n---\n## Cases\n| id | confidence | rule |\n| --- | --- | --- |\n| backend-one | 0.7 | r |\n| backend-missing | 0.7 | r |\n' \
    >"$r/.howl/dev/evolve/dev-x-a/SKILL.md"
  printf -- '---\nid: backend-one\nsource: [run a]\nstatus: resolved\n---\n**Rule**: status: keep.\n' >"$r/.howl/pm/study/cases/backend-one.md"
  out=$(bash "$0" dev-x-a --root "$r")
  [ ! -e "$r/.agents/skills/dev-x-a" ] && echo "$out" | grep -q "^evolve: plan for dev-x-a (1 cases)" || { echo "fail: plan wrote or miscounted: $out"; exit 1; }
  out=$(bash "$0" dev-x-a --root "$r" --apply)
  [ -f "$r/.agents/skills/dev-x-a/SKILL.md" ] && [ "$(readlink "$r/.claude/skills/dev-x-a")" = "../../.agents/skills/dev-x-a" ] \
    && [ -f "$r/.claude/skills/dev-x-a/SKILL.md" ] || { echo "fail: install/link"; exit 1; }
  grep -qx "status: evolved" "$r/.howl/pm/study/cases/backend-one.md" \
    && grep -qx "source: \[run a, skill dev-x-a\]" "$r/.howl/pm/study/cases/backend-one.md" \
    && grep -qx '\*\*Rule\*\*: status: keep.' "$r/.howl/pm/study/cases/backend-one.md" || { echo "fail: case update"; cat "$r/.howl/pm/study/cases/backend-one.md"; exit 1; }
  set +e; bash "$0" dev-x-a --root "$r" --apply >/dev/null 2>&1; [ $? = 1 ] || { echo "fail: overwrite not refused"; exit 1; }; set -e
  bash "$0" dev-x-a --root "$r" --apply --force >/dev/null
  [ "$(grep -c 'skill dev-x-a' "$r/.howl/pm/study/cases/backend-one.md")" = 1 ] || { echo "fail: --force re-run not idempotent"; exit 1; }
  mkdir -p "$r/.howl/pm/evolve/pm-x-b" && printf -- '---\nname: pm-x-b\n---\n## Source\nbrief\n' >"$r/.howl/pm/evolve/pm-x-b/SKILL.md"
  bash "$0" pm-x-b --root "$r" --apply | tail -1 | grep -qx "evolve: installed pm-x-b (brief)" || { echo "fail: brief"; exit 1; }
  set +e; bash "$0" nope --root "$r" >/dev/null 2>&1; [ $? = 2 ] || { echo "fail: bad name must exit 2"; exit 1; }; set -e
  echo "self-check: ok (plan no-op, copy + relative symlink, member case evolved once, refuse/--force, brief, exit 2)"
}

name="" root="" force=0 apply=0
while [ $# -gt 0 ]; do
  case "$1" in
    --self-check) self_check; exit 0 ;;
    -h|--help) usage; exit 0 ;;
    --root) root=${2:?--root needs a dir}; shift ;;
    --force) force=1 ;;
    --apply) apply=1 ;;
    -*) fail "unknown option $1" 2 ;;
    *) [ -z "$name" ] || fail "one name only" 2; name=$1 ;;
  esac
  shift
done
[ -n "$name" ] || { usage >&2; exit 2; }
[ -n "$root" ] || root=$(git rev-parse --show-toplevel 2>/dev/null || pwd)
install "$name" "$root" "$force" "$apply"
