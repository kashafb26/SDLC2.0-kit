#!/usr/bin/env bash
# Install this repo's skills and agents into Claude Code.
#
#   ./install.sh                     symlink into ~/.claude/{skills,agents}
#   ./install.sh --project <dir>     symlink into <dir>/.claude/{skills,agents}
#   ./install.sh --copy              copy instead of symlink (combine with --project)
#   ./install.sh --uninstall         remove links that point into this repo
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="$HOME/.claude"
MODE=link

while [[ $# -gt 0 ]]; do
  case "$1" in
    --project) TARGET="$(cd "$2" && pwd)/.claude"; shift 2 ;;
    --copy) MODE=copy; shift ;;
    --uninstall) MODE=uninstall; shift ;;
    -h|--help) sed -n '2,8p' "$0"; exit 0 ;;
    *) echo "Unknown option: $1" >&2; exit 1 ;;
  esac
done

mkdir -p "$TARGET/skills" "$TARGET/agents"

install_one() { # <source> <dest>
  local src="$1" dest="$2"
  if [[ -L "$dest" ]]; then
    rm "$dest"
  elif [[ -e "$dest" ]]; then
    echo "  skip  $dest (exists and is not a symlink; remove it manually to replace)"
    return
  fi
  if [[ "$MODE" == copy ]]; then cp -R "$src" "$dest"; else ln -s "$src" "$dest"; fi
  echo "  $MODE  $dest"
}

uninstall_one() { # <dest>
  local dest="$1"
  if [[ -L "$dest" && "$(readlink "$dest")" == "$REPO"/* ]]; then
    rm "$dest"; echo "  removed  $dest"
  fi
}

echo "Target: $TARGET"
for skill in "$REPO"/phases/*/skills/*/; do
  [[ -f "$skill/SKILL.md" ]] || continue
  skill="${skill%/}"
  dest="$TARGET/skills/$(basename "$skill")"
  if [[ "$MODE" == uninstall ]]; then uninstall_one "$dest"; else install_one "$skill" "$dest"; fi
done
for agent in "$REPO"/phases/*/agents/*.md; do
  [[ -f "$agent" ]] || continue
  dest="$TARGET/agents/$(basename "$agent")"
  if [[ "$MODE" == uninstall ]]; then uninstall_one "$dest"; else install_one "$agent" "$dest"; fi
done
echo "Done. Restart Claude Code (or start a new session) to pick up changes."
