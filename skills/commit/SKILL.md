---
name: commit
description: Split the uncommitted changes of the current repository into atomic, easy-to-revert commits in a logical order, propose the list for review, then create them following its message rules plus the project and global agent instructions. Use when the user asks to commit, to create commits, or to commit what is pending.
---

# Commit

Turns the uncommitted changes of a repository into a reviewed list of atomic commits, then creates them.

Commit message rules come from:
- Message Rules below.
- Project: the repository `AGENTS.md` or `CLAUDE.md` and its rules folder (`.agents/rules/`, `.claude/rules/`); a rule marked `Overrides global:` wins (for example, a required ticket id in the subject).
- Global: the user's global agent instructions, when present (language, AI attribution, confirmation).

## Message Rules
- Ensure commits follow Conventional Commits (`feat:`, `fix:`, `chore:`...).
- Ensure each commit holds one logical change, so that it can be reverted on its own.
- Ensure the subject uses the imperative mood (`add`, `fix`, `remove`), so that it completes "If applied, this commit will ...".
- Ensure the subject has at most 50 characters, is lowercase after the type and has no trailing period or ellipsis.
- Ensure a blank line separates the subject from the body.
- Ensure body lines wrap at 72 characters.
- Ensure the body explains why the change is needed, not how it was made.
- Ensure breaking changes add a `BREAKING CHANGE:` footer stating what breaks and how to migrate.
- Ensure ticket references go in a `Refs:` footer, when the project does not require them in the subject.
- Ensure the subject states the effect on the product or system, not the activity (`fix: prevent duplicate orders on retry`, not `fix: change order service`).
- Ensure type, scope and ticket format match the repository's recent history (`git log --oneline -20`) when project rules do not define them.
- Ensure a body is added when the reason is not obvious from the subject, using bullets for several points.
- Do not write generic commit subjects (`update`, `fix stuff`, `wip`) or list file names in them.
- Do not use `and` in a subject; split the commit instead.

## History Safety
- Local-only commit: a commit that no remote branch contains (`git fetch --quiet`, then `git branch -r --contains <hash>` prints nothing).
- Shared branch: `main`, `master`, `develop`, `release/*`, or any branch someone else pushes to.
- Ensure amend, fixup, autosquash and rebase touch only local-only commits on a non-shared branch.
- Ensure every history rewrite is listed in the proposal and confirmed before it runs.
- Ensure a branch behind its upstream is synced with `git pull --rebase --autostash` when it only has local-only commits, so that no merge commit is created.
- Do not rewrite a commit that a remote branch contains; add a new commit instead.
- Do not force push unless the user asks; then use `git push --force-with-lease`, never `--force`.

## Invocation
```
/commit
- FOCUS item        # optional, free text (e.g., "only the docs", "exclude config")
```

## Steps
1. Read the state, trimming output:
   - `git fetch --quiet`, then `git status -sb` (branch, ahead and behind its upstream).
   - `git log --oneline @{u}..` for local-only commits, when the branch has an upstream.
   - `git diff --stat` and `git diff --cached --stat`.
   - `git diff -U0 <file>` per file, only for files whose purpose is unclear from the stat.
   - Untracked files: read only the parts needed to understand their purpose.
2. Load the commit rules from Message Rules and the project and global instructions (see above). When the project requires a ticket id taken from the branch name and the branch has none, ask the user for it.
3. Group the changes into commits, aiming for commits that `git revert <hash>` can undo alone, without conflicts and leaving the code working:
   - Group by purpose (one feature, one fix, one refactor), never by file type (no "all tests", "all types" or "all styles" commit).
   - Put every file of one purpose in the same commit: the code, its tests, its types, its styles, its translations and its docs.
   - Keep each file in a single commit of the batch; split a file only when its parts belong to different purposes and their hunks are far apart (not touching or adjacent lines).
   - Keep together what breaks if separated: a rename with its call sites, a new symbol with its first user, a moved file with its import updates.
   - Keep formatting-only or style-only changes in their own commit, unless they touch the same lines as another change.
   - Keep behavior changes, refactors and dependency upgrades in separate commits.
   - Plan a change that corrects a local-only commit of this branch as `git commit --fixup=<hash>`, not as a new "fix review" commit.
   - Prefer fewer cohesive commits over many small ones that touch the same files.
   - Leave out files that look accidental or sensitive (`.env`, credentials, build output, local config) and list them.
4. Order the commits so that each one builds and passes on its own:
   - Base before dependent (types, utilities, config before their consumers).
   - Refactors and renames before the features that use them.
   - Fixes and features before docs that describe them, unless the docs are independent.
5. Check every commit against these revert questions, and merge or regroup commits until all answers are "no":
   - Does a later commit in the batch change the same lines or adjacent lines? (revert conflict)
   - Does a later commit use something this commit adds? (revert breaks the build)
   - Would reverting it leave half of a change behind (code without its tests, a call without its function)?
6. Write each message following the loaded rules, and check the subject length with a count, not by eye.
7. Propose the list and stop for confirmation. For each commit show:
   - Files (and which part of a file when it is split).
   - The full message (subject, blank line, body).
   - Files that appear in more than one commit, with the reason.
   - Then: excluded files with the reason, and any dependency between commits that affects reverting.
   - History actions (fixup targets, autosquash, `pull --rebase`), each with proof that it only touches local-only commits.
8. After confirmation, create the commits in order:
   - Whole files: `git add <file>`.
   - Part of a file: build the staged version and stage it without interactive flags (for example, `git show HEAD:<file> | <edit> | git hash-object -w --stdin` then `git update-index --cacheinfo 100644,<hash>,<file>`, or `git apply --cached <patch>`).
   - Check `git diff --cached --stat` matches the planned content before each commit.
   - Pass the message with `git commit -F -` and a heredoc, so that line breaks are kept.
   - Run the narrowest check that covers code changes before committing them (tests or typecheck of the affected module).
   - Fold fixups with `git rebase --autosquash <oldest-target>^` (non-interactive since Git 2.44), after re-checking History Safety.
   - Sync a branch behind its upstream as History Safety states, after the commits are created.
9. Verify: `git log --format='%h %s' -<n>` and `git status --short`.
10. Report in chat, max 8 lines: commits created (hash and subject), hook results, files left uncommitted and why.

## Restrictions
- Do not commit before the user confirms the proposed list.
- Do not use `--no-verify` or `git push` unless the user asks.
- Do not amend, fixup, rebase or reset outside the limits of History Safety.
- Do not use interactive flags (`git add -p`, `git rebase -i`).
- Do not stage everything with `git add -A` or `git add .`.
- Do not mix unrelated changes in one commit to reduce the number of commits.
- Do not fix hook failures by bypassing them; fix the cause, then create a new commit.
