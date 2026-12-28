#!/usr/bin/env python3
import json
import re
import sys

IGNORE_MARKER = "secret-scan:ignore"

KEY_FORMATS = {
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

CREDENTIALS_IN_USE = {
    "Bearer token": r"(?i)\bbearer\s+(?P<value>[A-Za-z0-9._~+/-]{20,}=*)",
    "Password in URL": r"(?i)\b[a-z][a-z0-9+.-]*://[^\s/:@]+:(?P<value>[^\s/@]{3,})@[^\s/]+",
}

SECRET_NAME = (
    r"(?i)(?:password|passwd|pwd|secret|token|api[_-]?key|access[_-]?key|private[_-]?key)[\w.-]*[\"']?"
)
TYPE_ANNOTATION = r"(?:\s*:\s*[A-Za-z_][\w<>\[\]|. ]*?)?"
QUOTED_ASSIGNMENT = {
    "Credential assignment": SECRET_NAME
    + TYPE_ANNOTATION
    + r"\s*[:=]\s*(?P<quote>[\"'`])(?P<value>[^\"'`\s]{8,})(?P=quote)",
}
ANY_ASSIGNMENT = {
    "Credential assignment": SECRET_NAME + r"\s*[:=]\s*[\"'`]?(?P<value>[^\s\"'`#]{8,})",
}

PLACEHOLDER = re.compile(
    r"(?i)^(?:your|change|replace|example|sample|dummy|fake|test|todo|xxx|\*+|<|\$|\{|\[|\.\.\.|process\.env|import\.meta"
    r"|os\.environ|os\.getenv|system\.getenv|env\.|null|undefined|true|false|https?:|/|\./)"
)
IDENTIFIER_LIKE = re.compile(r"^[a-z]+(?:[-._][a-z]+)+$")

CONFIG_FILE = re.compile(r"(?:^|/)\.env(?:\.[^/]*)?$|\.(?:ya?ml|toml|ini|cfg|conf|properties)$")
RELAXED_FILE = re.compile(
    r"\.(?:example|mdx?)$|\.(?:test|spec|stories)\.[^/]+$|Test\.java$|(?:^|/)test_[^/]+\.py$"
    r"|(?:^|/)(?:e2e|node_modules|src/test)/|(?:^|/)(?:pnpm-lock\.yaml|package-lock\.json|yarn\.lock)$"
)

CARD = re.compile(r"\b(?:\d[ -]?){13,19}\b")

WRITE_ADVICE = (
    "Do not write the value anywhere, including through another tool. Read it from an environment variable or the "
    "project's secret store, and document only its name with a placeholder. If it is not a secret, append "
    f"`{IGNORE_MARKER}` to that line."
)
PROMPT_ADVICE = (
    "Remove it or replace it with a placeholder and send the message again. If it is not a secret, append "
    f"`{IGNORE_MARKER}` to that line."
)


def is_real_value(value: str) -> bool:
    return not (PLACEHOLDER.search(value) or IDENTIFIER_LIKE.search(value) or re.search(r"[()]", value))


def passes_luhn(digits: str) -> bool:
    total = 0
    for index, char in enumerate(reversed(digits)):
        digit = int(char) * (2 if index % 2 else 1)
        total += digit - 9 if digit > 9 else digit
    return total % 10 == 0


def has_card_number(line: str) -> bool:
    for match in CARD.finditer(line):
        digits = re.sub(r"\D", "", match.group())
        if len(set(digits)) > 1 and passes_luhn(digits):
            return True
    return False


def find_secrets(text: str, credential_patterns: dict, include_cards: bool = False) -> list:
    findings = []
    for number, line in enumerate(text.splitlines(), start=1):
        if IGNORE_MARKER in line:
            continue
        labels = [label for label, pattern in KEY_FORMATS.items() if re.search(pattern, line)]
        labels += [
            label
            for label, pattern in credential_patterns.items()
            if any(is_real_value(match["value"]) for match in re.finditer(pattern, line))
        ]
        if include_cards and has_card_number(line):
            labels.append("Payment card number")
        findings += [f"line {number}: {label}" for label in labels]
    return findings


def credential_patterns_for(path: str) -> dict:
    if RELAXED_FILE.search(path):
        return {}
    assignment = ANY_ASSIGNMENT if CONFIG_FILE.search(path) else QUOTED_ASSIGNMENT
    return {**CREDENTIALS_IN_USE, **assignment}


def check(event: dict) -> tuple:
    if event.get("hook_event_name") == "UserPromptSubmit":
        patterns = {**CREDENTIALS_IN_USE, **ANY_ASSIGNMENT}
        return "your message", PROMPT_ADVICE, find_secrets(event.get("prompt") or "", patterns, include_cards=True)

    tool_input = event.get("tool_input") or {}
    if event.get("tool_name") == "Bash":
        return "the command", WRITE_ADVICE, find_secrets(tool_input.get("command") or "", CREDENTIALS_IN_USE)

    path = tool_input.get("file_path") or tool_input.get("notebook_path") or ""
    content = tool_input.get("content") or tool_input.get("new_string") or tool_input.get("new_source") or ""
    return path, WRITE_ADVICE, find_secrets(content, credential_patterns_for(path))


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    if not isinstance(event, dict):
        return 0

    target, advice, findings = check(event)
    if not findings:
        return 0

    print(f"Blocked: possible secret in {target}:", *findings, advice, sep="\n", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
