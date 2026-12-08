#!/usr/bin/env python3
import json
import re
import sys

PATTERNS = {
    "AWS access key": r"\b(?:AKIA|ASIA|AGPA|AIDA|AROA)[0-9A-Z]{16}\b",
    "GitHub token": r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})\b",
    "Anthropic API key": r"\bsk-ant-[A-Za-z0-9_-]{20,}",
    "OpenAI API key": r"\bsk-(?:proj-)?[A-Za-z0-9_-]{32,}",
    "Slack token": r"\bxox[abprs]-[A-Za-z0-9-]{10,}",
    "Google API key": r"\bAIza[0-9A-Za-z_-]{35}\b",
    "Stripe key": r"\b[rs]k_live_[0-9A-Za-z]{20,}",
    "Private key block": r"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY(?: BLOCK)?-----",
    "JWT": r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}",
    "Bearer token": r"(?i)\bbearer\s+[A-Za-z0-9._~+/-]{20,}=*",
    "Basic auth in URL": r"(?i)\b[a-z][a-z0-9+.-]*://[^\s/:@]+:[^\s/@]{3,}@[^\s/]+",
    "Credential assignment": (
        r"(?i)\b[\w.-]*(?:password|passwd|pwd|secret|token|api[_-]?key|access[_-]?key|private[_-]?key|client[_-]?secret)"
        r"[\w.-]*[\"']?\s*[:=]\s*[\"']?(?!\s)(?!process\.env|import\.meta|os\.environ|os\.getenv|System\.getenv|env\.)(?![<$\{(\[*xX.]*[\"'\s]*$)[^\s\"'`<>$\{}]{8,}"
    ),
}

CARD = re.compile(r"\b(?:\d[ -]?){13,19}\b")


def luhn(digits: str) -> bool:
    total = 0
    for i, ch in enumerate(reversed(digits)):
        n = int(ch)
        if i % 2:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0


def find_matches(text: str) -> list[str]:
    found = [name for name, pattern in PATTERNS.items() if re.search(pattern, text)]
    for m in CARD.finditer(text):
        digits = re.sub(r"\D", "", m.group())
        if 13 <= len(digits) <= 19 and len(set(digits)) > 1 and luhn(digits):
            found.append("Payment card number")
            break
    return found


def main() -> int:
    try:
        prompt = json.load(sys.stdin).get("prompt", "")
    except (json.JSONDecodeError, AttributeError):
        return 0

    found = find_matches(prompt)
    if not found:
        return 0

    print(
        json.dumps(
            {
                "decision": "block",
                "reason": "Prompt blocked, possible sensitive data: "
                + ", ".join(found)
                + ". Remove or replace it with a placeholder and send it again.",
            }
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
