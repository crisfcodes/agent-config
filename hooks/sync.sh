#!/usr/bin/env bash
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO"

[ -d "$(git rev-parse --git-path rebase-merge)" ] && exit 0
[ -d "$(git rev-parse --git-path rebase-apply)" ] && exit 0

unit_of() {
  case "$1" in
    skills/*/*) echo "$1" | cut -d/ -f1-2 ;;
    *) echo "$1" ;;
  esac
}

message_for() {
  local unit="$1" verb
  if [ -z "$(git ls-tree -r --name-only HEAD -- "$unit")" ]; then
    verb=add
  elif [ ! -e "$unit" ]; then
    verb=remove
  else
    verb=update
  fi
  case "$unit" in
    AGENTS.md) echo "docs: $verb global conventions" ;;
    README.md) echo "docs: $verb readme" ;;
    rules/*.md) echo "docs: $verb $(basename "$unit" .md) rule" ;;
    skills/*) echo "docs: $verb $(basename "$unit") skill" ;;
    *) echo "chore: $verb $(basename "$unit")" ;;
  esac | cut -c1-50
}

pull() {
  git pull --quiet --rebase --autostash
}

push() {
  git status --porcelain --untracked-files=all |
    cut -c4- | while IFS= read -r path; do unit_of "$path"; done | sort -u |
    while IFS= read -r unit; do
      git add -A -- "$unit"
      git diff --cached --quiet || git commit --quiet -m "$(message_for "$unit")"
    done
  if [ -n "$(git log --oneline '@{u}..' 2>/dev/null)" ]; then
    git pull --quiet --rebase --autostash && git push --quiet
  fi
}

"$1"
