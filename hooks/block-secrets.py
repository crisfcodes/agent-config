#!/usr/bin/env python3
"""
SECRET GUARD

Stops passwords, keys and card numbers from being shared or saved by accident.

When it runs (Claude Code starts it automatically):
  1. The user sends a message      -> checked before Claude sees it.
  2. Claude is about to save a file -> checked before the file is saved.
  3. Claude is about to run a command -> checked before the command runs.

What happens:
  - Nothing suspicious: work continues and nothing is shown.
  - Possible secret: the action is stopped, with a note saying which line and
    which kind of secret. The secret itself is never shown.

False alarm? Add  secret-scan:ignore  to that line and it will be skipped.

How to read this file: Part 1 lists what counts as a secret, Part 2 what is
let through, Part 3 how strict each situation is, and Part 4 does the check.
"""

import json
import re
import sys

# ----------------------------------------------------------------------------
# PART 1: WHAT COUNTS AS A SECRET
# Each line has a name (shown in the warning) and the text shape to look for.
# ----------------------------------------------------------------------------

# Keys that are easy to recognize because each company gives them a fixed shape.
KNOWN_KEYS = {
    "AWS access key": r"\b(?:AKIA|ASIA|AGPA|AIDA|AROA)[0-9A-Z]{16}\b",
    "GitHub token": r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})",
    "Anthropic API key": r"\bsk-ant-[A-Za-z0-9_-]{20,}",
    "OpenAI API key": r"\bsk-(?!ant-)(?:proj-)?[A-Za-z0-9_-]{20,}",
    "Slack token": r"\bxox[abprs]-[A-Za-z0-9-]{10,}",
    "Google API key": r"\bAIza[0-9A-Za-z_-]{35}",
    "Stripe key": r"\b[rs]k_live_[0-9A-Za-z]{20,}",
    "Private key block": r"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY(?: BLOCK)?-----",
    "JWT": r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}",
}

# Credentials written where they are used: "Bearer <token>" and
# "https://<user>:<password>@<site>".
LOGIN_DETAILS = {
    "Bearer token": r"(?i)\bbearer\s+(?P<value>[A-Za-z0-9._~+/-]{20,}=*)",
    "Password in URL": r"(?i)\b[a-z][a-z0-9+.-]*://[^\s/:@]+:(?P<value>[^\s/@]{3,})@[^\s/]+",
}

# A name that sounds secret followed by a value, such as: password = <value>
SECRET_NAME = (
    r"(?i)(?:password|passwd|pwd|secret|token|api[_-]?key|access[_-]?key|private[_-]?key)[\w.-]*[\"']?"
)
OPTIONAL_CODE_TYPE = r"(?:\s*:\s*[A-Za-z_][\w<>\[\]|. ]*?)?"
EQUALS_OR_COLON = r"\s*[:=]\s*"

# In code, only values inside quotes count: without quotes it is a reference.
PASSWORD_IN_QUOTES = {
    "Credential assignment": SECRET_NAME
    + OPTIONAL_CODE_TYPE
    + EQUALS_OR_COLON
    + r"(?P<quote>[\"'`])(?P<value>[^\"'`\s]{8,})(?P=quote)",
}
# In messages and settings files, values usually have no quotes, so both count.
PASSWORD_WITH_OR_WITHOUT_QUOTES = {
    "Credential assignment": SECRET_NAME + EQUALS_OR_COLON + r"[\"'`]?(?P<value>[^\s\"'`#]{8,})",
}

CARD_NUMBER = re.compile(r"\b(?:\d[ -]?){13,19}\b")

# ----------------------------------------------------------------------------
# PART 2: WHAT IS LET THROUGH
# ----------------------------------------------------------------------------

IGNORE_MARKER = "secret-scan:ignore"

# Values that start like this are samples or references, not real secrets.
SAMPLE_VALUE = re.compile(
    r"(?i)^(?:your|change|replace|example|sample|dummy|fake|test|todo|xxx|\*+|<|\$|\{|\[|\.\.\.|process\.env|import\.meta"
    r"|os\.environ|os\.getenv|system\.getenv|env\.|null|undefined|true|false|https?:|/|\./)"
)
# Plain lowercase words joined together, such as: user-login-form
PLAIN_WORDS = re.compile(r"^[a-z]+(?:[-._][a-z]+)+$")
# Parentheses mean the program calculates the value, such as: getToken()
CALCULATED_VALUE = re.compile(r"[()]")

# ----------------------------------------------------------------------------
# PART 3: HOW STRICT EACH SITUATION IS
# Known keys (Part 1) are always checked. This part decides what else is.
# ----------------------------------------------------------------------------

SETTINGS_FILE = re.compile(r"(?:^|/)\.env(?:\.[^/]*)?$|\.(?:ya?ml|toml|ini|cfg|conf|properties)$")

# Tests, documentation and examples often contain made-up passwords.
FILE_WITH_MADE_UP_VALUES = re.compile(
    r"\.(?:example|mdx?)$|\.(?:test|spec|stories)\.[^/]+$|Test\.java$|(?:^|/)test_[^/]+\.py$"
    r"|(?:^|/)(?:e2e|node_modules|src/test)/|(?:^|/)(?:pnpm-lock\.yaml|package-lock\.json|yarn\.lock)$"
)

EXTRA_CHECKS_FOR_MESSAGES = {**LOGIN_DETAILS, **PASSWORD_WITH_OR_WITHOUT_QUOTES}
EXTRA_CHECKS_FOR_COMMANDS = LOGIN_DETAILS


def extra_checks_for_file(path):
    if FILE_WITH_MADE_UP_VALUES.search(path):
        return {}
    if SETTINGS_FILE.search(path):
        return {**LOGIN_DETAILS, **PASSWORD_WITH_OR_WITHOUT_QUOTES}
    return {**LOGIN_DETAILS, **PASSWORD_IN_QUOTES}


ADVICE_FOR_USER = (
    "Remove it or replace it with a placeholder and send the message again. If it is not a secret, append "
    f"`{IGNORE_MARKER}` to that line."
)
ADVICE_FOR_CLAUDE = (
    "Do not write the value anywhere, including through another tool. Read it from an environment variable or the "
    "project's secret store, and document only its name with a placeholder. If it is not a secret, append "
    f"`{IGNORE_MARKER}` to that line."
)

# ----------------------------------------------------------------------------
# PART 4: THE CHECK
# ----------------------------------------------------------------------------


def looks_real(value):
    return not (SAMPLE_VALUE.search(value) or PLAIN_WORDS.search(value) or CALCULATED_VALUE.search(value))


def is_valid_card(digits):
    """Apply the Luhn formula, the arithmetic check that every real card number passes."""
    total = 0
    for position, digit in enumerate(reversed(digits)):
        number = int(digit)
        if position % 2 == 1:
            number *= 2
        if number > 9:
            number -= 9
        total += number
    return total % 10 == 0


def has_card_number(line):
    for match in CARD_NUMBER.finditer(line):
        digits = re.sub(r"\D", "", match.group())
        all_digits_equal = len(set(digits)) == 1
        if is_valid_card(digits) and not all_digits_equal:
            return True
    return False


def find_secrets(text, extra_checks, check_cards=False):
    """Read the text line by line and list what was found, such as "line 2: GitHub token"."""
    found = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        if IGNORE_MARKER in line:
            continue

        for name, shape in KNOWN_KEYS.items():
            if re.search(shape, line):
                found.append(f"line {line_number}: {name}")

        for name, shape in extra_checks.items():
            if any(looks_real(match["value"]) for match in re.finditer(shape, line)):
                found.append(f"line {line_number}: {name}")

        if check_cards and has_card_number(line):
            found.append(f"line {line_number}: Payment card number")
    return found


def stop_if_secret(found, place, advice):
    if not found:
        return
    print(f"Blocked: possible secret in {place}:", *found, advice, sep="\n", file=sys.stderr)
    sys.exit(2)  # Claude Code understands 2 as "stop this action".


def check_message(message):
    found = find_secrets(message, EXTRA_CHECKS_FOR_MESSAGES, check_cards=True)
    stop_if_secret(found, "your message", ADVICE_FOR_USER)


def check_command(command):
    found = find_secrets(command, EXTRA_CHECKS_FOR_COMMANDS)
    stop_if_secret(found, "the command", ADVICE_FOR_CLAUDE)


def check_file(path, new_text):
    found = find_secrets(new_text, extra_checks_for_file(path))
    stop_if_secret(found, path, ADVICE_FOR_CLAUDE)


def read_event():
    """Read what Claude Code says is about to happen. Unreadable input is let through."""
    try:
        event = json.load(sys.stdin)
    except json.JSONDecodeError:
        return {}
    return event if isinstance(event, dict) else {}


def main():
    event = read_event()
    details = event.get("tool_input") or {}

    if event.get("hook_event_name") == "UserPromptSubmit":
        check_message(event.get("prompt") or "")
    elif event.get("tool_name") == "Bash":
        check_command(details.get("command") or "")
    else:
        path = details.get("file_path") or details.get("notebook_path") or ""
        new_text = details.get("content") or details.get("new_string") or details.get("new_source") or ""
        check_file(path, new_text)


if __name__ == "__main__":
    main()
