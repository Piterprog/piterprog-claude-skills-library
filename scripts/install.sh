#!/bin/sh
# Install skills from this library into ~/.claude/skills (or a project's .claude/skills)
# without the plugin marketplace. POSIX sh: works on any Linux (bash, dash,
# BusyBox ash on Alpine) and on macOS.
#
#   sh scripts/install.sh                      # list available skills
#   sh scripts/install.sh devops-way           # copy one skill (global)
#   sh scripts/install.sh --all                # copy all skills (global)
#   sh scripts/install.sh --link devops-way    # symlink instead of copy (updates on git pull)
#   sh scripts/install.sh --project devops-way # install into ./.claude/skills
#   sh scripts/install.sh --force devops-way   # replace an existing install
set -eu

ROOT=$(cd -P "$(dirname "$0")/.." && pwd)
DEST="${CLAUDE_SKILLS_DIR:-${HOME:?HOME is not set}/.claude/skills}"
MODE=copy
ALL=0
FORCE=0
NAMES=""

usage() { sed -n '2,13p' "$0" | sed 's/^# \{0,1\}//'; }

for arg in "$@"; do
  case "$arg" in
    --link) MODE=link ;;
    --project) DEST="$(pwd)/.claude/skills" ;;
    --all) ALL=1 ;;
    --force) FORCE=1 ;;
    -h|--help) usage; exit 0 ;;
    -*) echo "Unknown option: $arg" >&2; usage >&2; exit 1 ;;
    *)
      case "$arg" in
        *[!a-z0-9-]*|"") echo "Invalid skill name: $arg" >&2; exit 1 ;;
      esac
      NAMES="$NAMES $arg" ;;
  esac
done

# Print one skill directory per line: plugins/<plugin>/skills/<skill>
list_dirs() {
  for f in "$ROOT"/plugins/*/skills/*/SKILL.md; do
    [ -f "$f" ] && dirname "$f"
  done
}

find_skill() {
  list_dirs | while IFS= read -r d; do
    if [ "$(basename "$d")" = "$1" ]; then echo "$d"; break; fi
  done
}

if [ "$ALL" -eq 0 ] && [ -z "$NAMES" ]; then
  echo "Available skills:"
  list_dirs | while IFS= read -r d; do echo "  $(basename "$d")"; done
  exit 0
fi

if [ "$ALL" -eq 1 ]; then
  NAMES=$(list_dirs | while IFS= read -r d; do basename "$d"; done)
fi

mkdir -p "$DEST"
for n in $NAMES; do
  src=$(find_skill "$n")
  if [ -z "$src" ]; then echo "Unknown skill: $n" >&2; exit 1; fi
  target="$DEST/$n"
  if [ -e "$target" ] || [ -L "$target" ]; then
    if [ "$FORCE" -eq 1 ]; then
      rm -rf "$target"
    else
      echo "Skip $n: $target already exists (use --force to replace)" >&2
      continue
    fi
  fi
  if [ "$MODE" = link ]; then
    ln -s "$src" "$target"
  else
    cp -R "$src" "$target"
  fi
  echo "Installed $n -> $target ($MODE)"
done
