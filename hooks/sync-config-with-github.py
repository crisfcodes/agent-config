#!/usr/bin/env python3
"""
CONFIGURATION SYNC

Keeps this configuration folder the same on every computer, using a copy
stored online (the Git repository on GitHub).

When it runs (Claude Code starts it automatically):
  - A session starts          -> "pull": download the latest version.
  - Claude finishes a reply   -> "push": save the changes and upload them.

Each changed file is saved as its own entry in the history, with an automatic
message such as "docs: update ui rule". A skill counts as one item, even when
several of its files changed.

If an earlier sync stopped halfway because two computers changed the same
text, it does nothing until a person resolves that conflict.

Usage: sync-config-with-github.py pull | sync-config-with-github.py push
"""

import subprocess
import sys
from pathlib import Path

CONFIG_FOLDER = Path(__file__).resolve().parent.parent
LONGEST_MESSAGE = 50


def git(*args):
    """Run a Git command in the configuration folder and return its answer. Stop if it fails."""
    result = subprocess.run(["git", *args], cwd=CONFIG_FOLDER, stdout=subprocess.PIPE, text=True, check=True)
    return result.stdout


def git_says_yes(*args):
    """Run a Git command that answers yes or no."""
    return subprocess.run(["git", *args], cwd=CONFIG_FOLDER, stdout=subprocess.DEVNULL).returncode == 0


def conflict_in_progress():
    return any(
        (CONFIG_FOLDER / git("rev-parse", "--git-path", name).strip()).is_dir()
        for name in ("rebase-merge", "rebase-apply")
    )


def item_for(path):
    """Return what is saved together: the whole folder for a skill, otherwise the file."""
    parts = path.split("/")
    if parts[0] == "skills" and len(parts) > 2:
        return "/".join(parts[:2])
    return path


def changed_items():
    # Each entry is a two-letter status, a space and the path: " M AGENTS.md".
    entries = git("status", "--porcelain", "--untracked-files=all", "--no-renames", "-z").split("\0")
    return sorted({item_for(entry[3:]) for entry in entries if entry})


def message_for(item):
    is_new = not git("ls-tree", "-r", "--name-only", "HEAD", "--", item)
    is_deleted = not (CONFIG_FOLDER / item).exists()
    action = "add" if is_new else "remove" if is_deleted else "update"

    name = Path(item).name
    if item == "AGENTS.md":
        message = f"docs: {action} global conventions"
    elif item == "README.md":
        message = f"docs: {action} readme"
    elif item.startswith("rules/") and item.endswith(".md"):
        message = f"docs: {action} {Path(item).stem} rule"
    elif item.startswith("skills/"):
        message = f"docs: {action} {name} skill"
    else:
        message = f"chore: {action} {name}"
    return message[:LONGEST_MESSAGE]


def save(item):
    message = message_for(item)
    git("add", "-A", "--", item)
    nothing_to_save = git_says_yes("diff", "--cached", "--quiet")
    if not nothing_to_save:
        git("commit", "--quiet", "-m", message)


def has_changes_to_upload():
    has_online_copy = git_says_yes("rev-parse", "--verify", "--quiet", "@{u}")
    return has_online_copy and git("log", "--oneline", "@{u}..") != ""


def pull():
    # Unsaved work is set aside during the download and put back afterwards.
    git("pull", "--quiet", "--rebase", "--autostash")


def push():
    # Forget any half-prepared save, so that each item gets its own entry. Files stay as they are.
    git("reset", "--quiet")
    for item in changed_items():
        save(item)
    if has_changes_to_upload():
        pull()
        git("push", "--quiet")


def main():
    actions = {"pull": pull, "push": push}
    if len(sys.argv) != 2 or sys.argv[1] not in actions:
        sys.exit("Usage: sync-config-with-github.py pull | sync-config-with-github.py push")
    if not conflict_in_progress():
        actions[sys.argv[1]]()


if __name__ == "__main__":
    main()
