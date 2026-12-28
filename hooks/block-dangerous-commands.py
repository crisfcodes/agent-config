#!/usr/bin/env python3
"""
COMMAND GUARD

Stops Claude from running commands that could destroy work or publish
something by accident.

When it runs (Claude Code starts it automatically):
  - Claude is about to run a command -> checked before the command runs.

What happens:
  - Everyday command: it runs and nothing is shown.
  - Risky command:    the user is asked to approve it first.
  - Dangerous command: it is stopped, and Claude is told what to do instead.

This is a safety net against mistakes. It cannot recognize every possible way
of writing a dangerous command.

How to read this file: Part 1 lists the dangerous commands, Part 2 the risky
ones, Part 3 the rules for uploading code, and Part 4 does the check.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

# "git", with or without options before the action, such as: git -C folder push
GIT = r"\bgit(?:\s+-[cC]\s+\S+|\s+--\S+)*\s+"

# ----------------------------------------------------------------------------
# PART 1: DANGEROUS COMMANDS (always stopped)
# Each line has the text shape to look for and the explanation that is shown.
# ----------------------------------------------------------------------------

DANGEROUS = {
    r"\bchmod\b.*\b0?777\b": "chmod 777 lets anyone change the file. Use 755 for scripts or 644 for other files.",
    r"\bmkfs(\.\w+)?\b|\bdd\b.*\bof=/dev/(?!null)|>\s*/dev/(sd|disk|nvme)": "this command can erase a disk.",
    GIT + r"(commit|push)\b.*--no-verify": "--no-verify skips the project's checks. Fix what they report and try again.",
    r"\bgh\s+repo\s+delete\b": "this deletes a whole repository.",
}

# These two span several steps, so they are searched in the whole command.
DANGEROUS_COMBINATIONS = {
    r"\b(curl|wget)\b[^|;&]*\|\s*(sudo\s+)?(ba|z)?sh\b": (
        "this runs a downloaded program without reading it. Download it to a file, read it, then run it."
    ),
    r":\(\)\s*\{": "this command copies itself until the computer freezes.",
}

# Folders that must never be deleted whole: the disk, the user's home, the
# current or parent folder, and the essential folders of a project.
HOME = rf"(?:~|\$HOME|\$\{{HOME\}}|{re.escape(str(Path.home()))})"
CRITICAL_FOLDER = re.compile(rf"/|/\*|{HOME}(?:/\*?)?|(?:\.|\.\.|\*|\.\*|\.git|src|\.claude|\.agents)/?")

DELETE = re.compile(r"(?:^|[\s/\\])rm\s")
WITH_EVERYTHING_INSIDE = re.compile(r"\s(?:-[a-zA-Z]*[rR][a-zA-Z]*|--recursive)\b")

# ----------------------------------------------------------------------------
# PART 2: RISKY COMMANDS (the user decides)
# ----------------------------------------------------------------------------

RISKY = {
    GIT + r"push\b.*--force-with-lease": "this rewrites the history stored online.",
    GIT + r"reset\b.*--hard": "this discards changes that were not saved in Git.",
    GIT + r"clean\b.*\s-[a-zA-Z]*f": "this deletes files that Git does not track.",
    GIT + r"(checkout|restore)\b.*\s\.(\s|$)": "this discards all current changes.",
    GIT + r"(branch\s+-D|stash\s+(drop|clear))\b": "this deletes a branch or stored changes.",
    r"(?:^|\s)sudo\s": "sudo runs the command with full control of the computer.",
    r"\b(pnpm|npm|yarn)\s+publish\b|\bwrangler\s+(deploy|publish|delete)\b": "this changes something public.",
}

# ----------------------------------------------------------------------------
# PART 3: UPLOADING CODE (git push)
# The main branch only changes through a reviewed pull request.
# ----------------------------------------------------------------------------

PUSH = re.compile(GIT + r"push\b")
OVERWRITE = re.compile(r"\s(?:--force|-[a-zA-Z]*f[a-zA-Z]*|\+\S+)(?=\s|$)")
SAFER_OVERWRITE = "--force-with-lease"
MAIN_BRANCH = re.compile(r"(?:\S*:)?(?:refs/heads/)?(?:main|master)")


def current_branch(folder):
    result = subprocess.run(["git", "-C", str(folder), "branch", "--show-current"], capture_output=True, text=True)
    return result.stdout.strip()


def problem_with_push(step, folder):
    if not PUSH.search(step):
        return None
    if OVERWRITE.search(step) and SAFER_OVERWRITE not in step:
        return f"this can erase other people's work online. Use git push {SAFER_OVERWRITE} instead."
    if any(MAIN_BRANCH.fullmatch(word) for word in step.split()):
        return "this changes the main branch directly. Push another branch and open a pull request."

    other_folder = re.search(r"\s-C\s+(\S+)", step)
    if other_folder:
        folder = folder / Path(other_folder[1]).expanduser()
    if current_branch(folder) in ("main", "master"):
        return "the main branch is active. Create another branch with git switch -c <type>/<name>, then push it."
    return None


# ----------------------------------------------------------------------------
# PART 4: THE CHECK
# ----------------------------------------------------------------------------


def hide_text(command):
    """Hide text that is only written, not run, such as the message in: git commit -m "message"."""
    multi_line_text = r"<<-?\s*([\"']?)(\w+)\1([^\n]*)\n.*?\n?\s*\2\b"
    quoted_text = r"\\.|\"((?:[^\"\\]|\\.)*)\"|'([^']*)'"

    def hide_quoted(match):
        text = match[1] or match[2] or ""
        is_important = CRITICAL_FOLDER.fullmatch(text) or MAIN_BRANCH.fullmatch(text)
        if match[0].startswith("\\"):
            return match[0]
        return text if is_important else '""'

    command = re.sub(multi_line_text, r"\3", command, flags=re.DOTALL)
    return re.sub(quoted_text, hide_quoted, command, flags=re.DOTALL)


def runs_quoted_text(visible_command):
    """Tell whether the quoted text is itself a command, as in: bash -c "command"."""
    return re.search(r"\b(ba|z)?sh\s+-\w*c\b|(?:^|[;&|(\n])\s*eval\s", visible_command)


def simplify(command):
    command = command.replace("\\\n", " ")
    visible = hide_text(command)
    if runs_quoted_text(visible):
        visible = re.sub(r"[\"']", " ", command)
    return re.sub(r"\d?>&\d", "", visible)


def split_steps(command):
    """Separate a chain such as "cd app && git push" into its steps."""
    return [step.strip() for step in re.split(r"[;&|\n()]+", command) if step.strip()]


def deletes_critical_folder(step):
    return (
        DELETE.search(step)
        and WITH_EVERYTHING_INSIDE.search(step)
        and any(CRITICAL_FOLDER.fullmatch(word) for word in step.split())
    )


def first_match(rules, text):
    return next((explanation for shape, explanation in rules.items() if re.search(shape, text)), None)


def find_danger(command, folder):
    danger = first_match(DANGEROUS_COMBINATIONS, command)
    if danger:
        return danger

    for step in split_steps(command):
        change_folder = re.fullmatch(r"cd\s+(\S+)", step)
        if change_folder:
            folder = folder / Path(change_folder[1]).expanduser()
        if deletes_critical_folder(step):
            return "this deletes a critical folder. Delete only the specific folders that can be generated again."
        danger = first_match(DANGEROUS, step) or problem_with_push(step, folder)
        if danger:
            return danger
    return None


def find_risk(command):
    return next(filter(None, (first_match(RISKY, step) for step in split_steps(command))), None)


def stop(explanation):
    print(f"Blocked by the command guard: {explanation}", file=sys.stderr)
    sys.exit(2)  # Claude Code understands 2 as "stop this action".


def ask_user(explanation):
    answer = {
        "hookEventName": "PreToolUse",
        "permissionDecision": "ask",
        "permissionDecisionReason": f"Please confirm: {explanation}",
    }
    print(json.dumps({"hookSpecificOutput": answer}))


def read_event():
    """Read what Claude Code says is about to happen. Unreadable input is let through."""
    try:
        event = json.load(sys.stdin)
    except json.JSONDecodeError:
        return {}
    return event if isinstance(event, dict) else {}


def main():
    event = read_event()
    command = simplify((event.get("tool_input") or {}).get("command") or "")
    folder = Path(event.get("cwd") or ".")

    danger = find_danger(command, folder)
    if danger:
        stop(danger)

    risk = find_risk(command)
    if risk:
        ask_user(risk)


if __name__ == "__main__":
    main()
