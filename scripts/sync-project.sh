#!/usr/bin/env sh
# Updates only what a project already adopted, so each project chooses its rules by keeping their files.
set -eu

SRC="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$(cd "${1:-.}" && pwd)"

# Legacy names -> current files. Remove this block once every project has migrated.
migrate() {
  old="$DEST/.agents/rules/$1"
  [ -f "$old" ] || return 0
  shift
  rm "$old"
  for name in "$@"; do cp "$SRC/rules/$name" "$DEST/.agents/rules/$name"; done
}
migrate coding-frontend.md typescript.md react.md
migrate coding-backend.md java.md
migrate testing-frontend.md vitest.md
migrate testing-backend.md junit.md

for file in "$DEST"/.agents/rules/*.md; do
  [ -e "$file" ] || continue
  name="$(basename "$file")"
  [ -f "$SRC/rules/$name" ] && cp "$SRC/rules/$name" "$file"
done

for dir in "$DEST"/.agents/skills/*/; do
  [ -d "$dir" ] || continue
  name="$(basename "$dir")"
  if [ -d "$SRC/skills/$name" ]; then
    rm -rf "$dir"
    cp -R "$SRC/skills/$name" "${dir%/}"
  fi
done

template="$DEST/.github/pull_request_template.md"
[ -f "$template" ] && cp "$SRC/templates/pull_request_template.md" "$template"

agents="$DEST/AGENTS.md"
if [ -f "$agents" ] && grep -q '<!-- team:start -->' "$agents"; then
  tmp="$(mktemp)"
  awk -v source="$SRC/AGENTS.md" '
    /<!-- team:start -->/ {
      while ((getline line < source) > 0) {
        if (line ~ /<!-- team:start -->/) copy = 1
        if (copy) print line
        if (line ~ /<!-- team:end -->/) copy = 0
      }
      skip = 1
      next
    }
    /<!-- team:end -->/ { skip = 0; next }
    !skip
  ' "$agents" > "$tmp"
  mv "$tmp" "$agents"
fi
