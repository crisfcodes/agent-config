#!/usr/bin/env sh
set -eu

SRC="$(cd "$(dirname "$0")" && pwd)"

link() {
  target="$1"
  source="$2"
  mkdir -p "$(dirname "$target")"
  if [ -e "$target" ] && [ ! -L "$target" ]; then
    mv "$target" "$target.backup.$(date +%Y%m%d%H%M%S)"
  fi
  ln -sfn "$source" "$target"
}

link_claude() {
  link "$HOME/.claude/CLAUDE.md" "$SRC/AGENTS.md"
  link "$HOME/.claude/rules" "$SRC/rules"
  for skill in "$SRC"/skills/*/; do
    link "$HOME/.claude/skills/$(basename "$skill")" "${skill%/}"
  done
}

setup_claude_hooks() {
  settings="$HOME/.claude/settings.json"
  [ -f "$settings" ] || echo '{}' > "$settings"
  tmp="$(mktemp)"
  jq --arg sync "$SRC/hooks/sync-config-with-github.py" '
    def entry($cmd; $timeout): {hooks: [{type: "command", command: $cmd, timeout: $timeout}]};
    def without_sync: map(select(all(.hooks[]?; (.command // "") | contains("hooks/sync") | not)));
    .hooks.SessionStart = ((.hooks.SessionStart // []) | without_sync) + [entry("\($sync) pull >/dev/null 2>&1 || true"; 30)]
    | .hooks.Stop = ((.hooks.Stop // []) | without_sync) + [entry("\($sync) push >/dev/null 2>&1 || true"; 60)]
    | .attribution = {commit: "", pr: "", sessionUrl: false}
    | .sandbox.enabled = true
  ' "$settings" > "$tmp"
  mv "$tmp" "$settings"
}

setup_git_credentials() {
  git -C "$SRC" config user.name crisfcodes
  git -C "$SRC" config user.email 20000951+crisfcodes@users.noreply.github.com
  git -C "$SRC" config --replace-all credential.https://github.com.helper ''
  git -C "$SRC" config --add credential.https://github.com.helper '!gh auth git-credential'
}

link_codex() {
  link "$HOME/.codex/AGENTS.md" "$SRC/AGENTS.md"
}

link_claude
if [ -z "${CI:-}" ]; then
  setup_claude_hooks
  setup_git_credentials
fi
link_codex
