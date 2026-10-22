#!/usr/bin/env bash
# Install this repo's skills and agents into Claude Code.
#
#   ./install.sh                     symlink into ~/.claude/{skills,agents}
#   ./install.sh --project <dir>     symlink into <dir>/.claude/{skills,agents}
#   ./install.sh --copy              copy instead of symlink (combine with --project)
#   ./install.sh --hide              with --project: keep the installed skills and agents out of the
#                                    project's git repository (adds them to its local .git/info/exclude,
#                                    which is never committed or pushed)
#   ./install.sh --uninstall         remove links that point into this repo (copies are not removed;
#                                    with --hide, also removes the exclude entries)
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="$HOME/.claude"
PROJECT_DIR=""
MODE=link
HIDE=false

while [[ $# -gt 0 ]]; do
  case "$1" in
    --project)
      [[ $# -ge 2 ]] || { echo "--project needs a directory" >&2; exit 1; }
      [[ -d "$2" ]] || { echo "Not a directory: $2" >&2; exit 1; }
      PROJECT_DIR="$(cd "$2" && pwd)"
      TARGET="$PROJECT_DIR/.claude"
      shift 2 ;;
    --copy) MODE=copy; shift ;;
    --hide) HIDE=true; shift ;;
    --uninstall) MODE=uninstall; shift ;;
    -h|--help) awk 'NR>1 && /^#/ {sub(/^# ?/, ""); print; next} NR>1 {exit}' "$0"; exit 0 ;;
    *) echo "Unknown option: $1" >&2; exit 1 ;;
  esac
done

if $HIDE && [[ -z "$PROJECT_DIR" ]]; then
  echo "--hide needs --project <dir>. A user-level install writes nothing inside any project, so there is nothing to hide." >&2
  exit 1
fi

[[ "$MODE" == uninstall ]] || mkdir -p "$TARGET/skills" "$TARGET/agents"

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

# --- --hide support: the project's local exclude file ------------------------------------------
# Patterns in .git/info/exclude are anchored to the repository root, so a project that is a
# subfolder of a larger repository needs its path prefix in the entries.

exclude_file() { # print the project's info/exclude path; fail if the project isn't in a git repo
  local f
  git -C "$PROJECT_DIR" rev-parse --git-dir >/dev/null 2>&1 || return 1
  f="$(git -C "$PROJECT_DIR" rev-parse --path-format=absolute --git-path info/exclude 2>/dev/null)" \
    || f="$(git -C "$PROJECT_DIR" rev-parse --git-path info/exclude)"   # older git: relative to the project
  [[ "$f" = /* ]] || f="$PROJECT_DIR/$f"
  printf '%s\n' "$f"
}

hide_in_git() {
  local f prefix line added=0 present=0 d
  if ! f="$(exclude_file)"; then
    echo "  hide  skipped: $PROJECT_DIR is not inside a git repository, so there is nothing to hide"
    return
  fi
  prefix="$(git -C "$PROJECT_DIR" rev-parse --show-prefix)"
  mkdir -p "$(dirname "$f")"
  touch "$f"
  if [[ -s "$f" && -n "$(tail -c1 "$f")" ]]; then printf '\n' >> "$f"; fi  # file didn't end with a newline
  for d in skills agents; do
    line="${prefix}.claude/$d/"
    if grep -qxF -- "$line" "$f"; then
      present=$((present + 1))
    else
      printf '%s\n' "$line" >> "$f"
      added=$((added + 1))
    fi
  done
  if (( added > 0 )); then
    echo "  hide  added $added entr$([[ $added -eq 1 ]] && echo y || echo ies) to $f"
  else
    echo "  hide  already hidden ($f)"
  fi
  if [[ -n "$(git -C "$PROJECT_DIR" ls-files -- .claude/skills .claude/agents)" ]]; then
    echo "  warn  some files under .claude/skills or .claude/agents are already tracked by git in this project."
    echo "        Hiding does not untrack them. If they are kit files, run:"
    echo "        git -C \"$PROJECT_DIR\" rm -r --cached .claude/skills .claude/agents   (then commit)"
  fi
}

unhide_in_git() {
  local f prefix tmp before after
  if ! f="$(exclude_file)"; then
    echo "  unhide  skipped: $PROJECT_DIR is not inside a git repository"
    return
  fi
  if [[ ! -f "$f" ]]; then echo "  unhide  nothing to remove"; return; fi
  prefix="$(git -C "$PROJECT_DIR" rev-parse --show-prefix)"
  before="$(wc -l < "$f" | tr -d ' ')"
  tmp="$(mktemp)"
  grep -vxF -e "${prefix}.claude/skills/" -e "${prefix}.claude/agents/" "$f" > "$tmp" || true
  cat "$tmp" > "$f"
  rm -f "$tmp"
  after="$(wc -l < "$f" | tr -d ' ')"
  echo "  unhide  removed $((before - after)) exclude entr$([[ $((before - after)) -eq 1 ]] && echo y || echo ies) from $f"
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

if $HIDE; then
  if [[ "$MODE" == uninstall ]]; then unhide_in_git; else hide_in_git; fi
fi
echo "Done. Restart Claude Code (or start a new session) to pick up changes."
