#!/usr/bin/env python3
"""Tests for sync-config-with-github.py. They use temporary copies, never the real repository."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("sync-config-with-github.py")
ENV = {
    **os.environ,
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_SYSTEM": os.devnull,
    "GIT_AUTHOR_NAME": "Test",
    "GIT_AUTHOR_EMAIL": "test@example.com",
    "GIT_COMMITTER_NAME": "Test",
    "GIT_COMMITTER_EMAIL": "test@example.com",
}


def git(folder, *args):
    result = subprocess.run(["git", *args], cwd=folder, env=ENV, capture_output=True, text=True, check=True)
    return result.stdout.strip()


def save(folder, path, text):
    file = folder / path
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(text)


def sync(folder, *args):
    script = folder / "hooks" / "sync-config-with-github.py"
    return subprocess.run([sys.executable, "-B", str(script), *args], env=ENV, capture_output=True, text=True)


class SyncTest(unittest.TestCase):
    def create_computers(self):
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root)
        online = root / "online.git"
        laptop = root / "laptop"
        desktop = root / "desktop"
        git(root, "init", "--quiet", "--bare", "-b", "main", str(online))
        git(root, "clone", "--quiet", str(online), str(laptop))
        git(laptop, "checkout", "--quiet", "-B", "main")
        save(laptop, "hooks/sync-config-with-github.py", SCRIPT.read_text())
        save(laptop, "AGENTS.md", "rules\n")
        save(laptop, "rules/ui.md", "ui\n")
        save(laptop, "skills/commit/SKILL.md", "commit\n")
        git(laptop, "add", "-A")
        git(laptop, "commit", "--quiet", "-m", "start")
        git(laptop, "push", "--quiet", "-u", "origin", "main")
        git(root, "clone", "--quiet", str(online), str(desktop))
        return laptop, desktop, online

    def assert_worked(self, result):
        self.assertEqual(result.returncode, 0, result.stderr)

    def messages_after_start(self, folder):
        return sorted(git(folder, "log", "--format=%s", "main").splitlines()[:-1])

    def test_push_saves_each_change_separately_and_uploads_them(self):
        laptop, _, online = self.create_computers()
        save(laptop, "AGENTS.md", "changed\n")
        save(laptop, "README.md", "new\n")
        (laptop / "rules/ui.md").unlink()
        save(laptop, "skills/commit/SKILL.md", "changed\n")
        save(laptop, "skills/commit/notes with space.md", "new\n")
        save(laptop, "hooks/other.py", "new\n")

        self.assert_worked(sync(laptop, "push"))

        self.assertEqual(
            self.messages_after_start(online),
            [
                "chore: add other.py",
                "docs: add readme",
                "docs: remove ui rule",
                "docs: update commit skill",
                "docs: update global conventions",
            ],
        )
        self.assertEqual(git(laptop, "status", "--porcelain"), "")

    def test_push_handles_a_renamed_file(self):
        laptop, _, online = self.create_computers()
        git(laptop, "mv", "rules/ui.md", "rules/design.md")

        self.assert_worked(sync(laptop, "push"))

        self.assertEqual(git(laptop, "status", "--porcelain"), "")
        self.assertIn("rules/design.md", git(online, "ls-tree", "-r", "--name-only", "main"))
        self.assertNotIn("rules/ui.md", git(online, "ls-tree", "-r", "--name-only", "main"))

    def test_push_limits_messages_to_50_characters(self):
        laptop, _, online = self.create_computers()
        save(laptop, f"rules/{'long-name-' * 8}.md", "new\n")

        self.assert_worked(sync(laptop, "push"))

        self.assertEqual(len(self.messages_after_start(online)[0]), 50)

    def test_push_does_nothing_without_changes(self):
        laptop, _, online = self.create_computers()

        self.assert_worked(sync(laptop, "push"))

        self.assertEqual(self.messages_after_start(online), [])

    def test_push_keeps_changes_made_on_another_computer(self):
        laptop, desktop, online = self.create_computers()
        save(desktop, "rules/java.md", "java\n")
        self.assert_worked(sync(desktop, "push"))
        save(laptop, "AGENTS.md", "changed\n")

        self.assert_worked(sync(laptop, "push"))

        self.assertEqual(self.messages_after_start(online), ["docs: add java rule", "docs: update global conventions"])

    def test_pull_downloads_changes_and_keeps_unsaved_work(self):
        laptop, desktop, _ = self.create_computers()
        save(laptop, "rules/java.md", "java\n")
        self.assert_worked(sync(laptop, "push"))
        save(desktop, "AGENTS.md", "unsaved\n")

        self.assert_worked(sync(desktop, "pull"))

        self.assertEqual((desktop / "rules/java.md").read_text(), "java\n")
        self.assertEqual((desktop / "AGENTS.md").read_text(), "unsaved\n")

    def test_does_nothing_while_a_conflict_is_being_resolved(self):
        laptop, _, online = self.create_computers()
        (laptop / ".git/rebase-merge").mkdir()
        save(laptop, "AGENTS.md", "changed\n")

        self.assert_worked(sync(laptop, "push"))

        self.assertEqual(self.messages_after_start(online), [])

    def test_rejects_an_unknown_action(self):
        laptop, _, _ = self.create_computers()

        for args in [(), ("delete",)]:
            with self.subTest(args=args):
                self.assertNotEqual(sync(laptop, *args).returncode, 0)


if __name__ == "__main__":
    unittest.main()
