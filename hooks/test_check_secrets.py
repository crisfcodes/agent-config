#!/usr/bin/env python3
import json
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("check-secrets.py")

GITHUB_TOKEN = "ghp_" + "a1B2" * 9
AWS_KEY = "AKIA" + "Z7Q4" * 4
STRIPE_KEY = "sk_" + "live_" + "a1B2" * 6
PRIVATE_KEY = "-----BEGIN " + "PRIVATE KEY-----"
CARD = "4111 1111 " + "1111 1111"
PASSWORD = "hunter2" + "-Zx9!"
QUOTED = "const password = " + f'"{PASSWORD}"'
BARE = "password" + f"={PASSWORD}"
URL = "postgres://admin:" + f"{PASSWORD}@db.internal/app"


def run(payload):
    raw = payload if isinstance(payload, str) else json.dumps(payload)
    return subprocess.run([sys.executable, str(SCRIPT)], input=raw, capture_output=True, text=True)


def prompt(text):
    return run({"hook_event_name": "UserPromptSubmit", "prompt": text})


def tool(name, **tool_input):
    return run({"hook_event_name": "PreToolUse", "tool_name": name, "tool_input": tool_input})


def write(path, content):
    return tool("Write", file_path=path, content=content)


class CheckSecretsTest(unittest.TestCase):
    def assert_blocked(self, result, label):
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn(label, result.stderr)

    def assert_allowed(self, result):
        self.assertEqual((result.returncode, result.stderr), (0, ""))

    def test_blocks_prompt_with_secret(self):
        for text, label in [
            (f"use {GITHUB_TOKEN}", "GitHub token"),
            (f"use {AWS_KEY}", "AWS access key"),
            (f"use {STRIPE_KEY}", "Stripe key"),
            (PRIVATE_KEY, "Private key block"),
            (BARE, "Credential assignment"),
            (QUOTED, "Credential assignment"),
            (URL, "Password in URL"),
            (f"pay with {CARD}", "Payment card number"),
        ]:
            with self.subTest(label=label):
                self.assert_blocked(prompt(text), label)

    def test_allows_prompt_without_secret(self):
        for text in ["explain the token flow", "password=your-password-here", "API_KEY=process.env.API_KEY"]:
            with self.subTest(text=text):
                self.assert_allowed(prompt(text))

    def test_never_prints_the_secret(self):
        self.assertNotIn(GITHUB_TOKEN, prompt(GITHUB_TOKEN).stderr)
        self.assertNotIn(PASSWORD, write("/p/src/a.ts", QUOTED).stderr)

    def test_blocks_writes_from_every_tool(self):
        self.assert_blocked(write("/p/src/a.ts", f"ok\n{QUOTED}"), "line 2: Credential assignment")
        self.assert_blocked(tool("Edit", file_path="/p/src/a.ts", old_string="", new_string=QUOTED), "Credential")
        self.assert_blocked(tool("NotebookEdit", notebook_path="/p/a.ipynb", new_source=QUOTED), "Credential")

    def test_checks_unquoted_values_only_in_config_files(self):
        for path in ["/p/.env", "/p/.env.local", "/p/app.yml", "/p/application.properties"]:
            with self.subTest(path=path):
                self.assert_blocked(write(path, BARE), "Credential assignment")
        self.assert_allowed(write("/p/src/a.ts", "const token = createSessionToken;"))

    def test_checks_only_key_formats_in_tests_docs_and_examples(self):
        for path in ["/p/a.test.ts", "/p/README.md", "/p/.env.example", "/p/e2e/a.ts", "/p/src/test/java/ATest.java"]:
            with self.subTest(path=path):
                self.assert_allowed(write(path, QUOTED))
                self.assert_blocked(write(path, GITHUB_TOKEN), "GitHub token")

    def test_checks_bash_commands_except_assignments(self):
        self.assert_blocked(tool("Bash", command=f"echo {GITHUB_TOKEN} > a.txt"), "GitHub token")
        self.assert_allowed(tool("Bash", command=BARE))
        self.assert_allowed(tool("Bash", command="git clone https://x:$TOKEN@github.com/a/b"))

    def test_allows_card_numbers_in_files(self):
        self.assert_allowed(write("/p/src/a.ts", CARD))

    def test_ignores_marked_lines_only(self):
        marked = f"{QUOTED} // secret-scan:ignore"
        self.assert_allowed(write("/p/src/a.ts", marked))
        self.assert_allowed(prompt(marked))
        self.assert_blocked(write("/p/src/a.ts", f"{marked}\n{QUOTED}"), "line 2")

    def test_allows_unreadable_or_unrelated_input(self):
        for payload in ["not json", "[]", {}, {"hook_event_name": "Stop"}]:
            with self.subTest(payload=payload):
                self.assert_allowed(run(payload))


if __name__ == "__main__":
    unittest.main()
