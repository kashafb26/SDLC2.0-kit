#!/usr/bin/env bash
# Build the Riverside fixture as a git repository with a scripted history, in a NEW target folder.
# Usage: build-history.sh <target-dir>   (target must not exist)
# Eval setup only: the kit never contains the .git folder itself.
set -euo pipefail
SRC="$(cd "$(dirname "$0")/src" && pwd)"
T="$1"
[ -e "$T" ] && { echo "target exists: $T" >&2; exit 1; }
cp -R "$SRC" "$T"
cd "$T"
git init -q -b main
git config user.name "Riverside Dev"
git config user.email "dev@riverside-lettings.example"
commit() { GIT_AUTHOR_DATE="$1T10:00:00" GIT_COMMITTER_DATE="$1T10:00:00" git commit -q -m "$2"; }
git add -A
commit 2025-03-03 "Initial import from the old repo"
touch_line() { printf '\n// %s\n' "$2" >> "$1"; git add "$1"; }
i=0
for d in 2025-11-04 2025-11-20 2025-12-09 2026-01-13 2026-01-27 2026-02-10 2026-03-03 2026-03-24 2026-04-14 2026-05-05 2026-06-09 2026-07-07 2026-08-18 2026-09-29; do
  i=$((i+1)); touch_line apps/api/src/routes/requests.js "fix: request handling tweak $i"; commit "$d" "Fix request handling ($i)"
done
for d in 2025-12-02 2026-02-17 2026-04-21 2026-06-30 2026-08-25 2026-10-06; do
  touch_line apps/worker/src/worker.js "notifications change"; commit "$d" "Worker: notification change"
done
for d in 2026-01-20 2026-05-12 2026-09-15; do
  touch_line packages/shared/src/index.js "sla tweak"; commit "$d" "Shared: SLA rule tweak"
done
for d in 2026-02-24 2026-06-16 2026-09-08 2026-10-13; do
  touch_line apps/web/src/pages/Board.jsx "board ui"; commit "$d" "Board UI"
done
echo "built $T at $(git rev-parse --short HEAD)"
