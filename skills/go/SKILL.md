---
name: go
description: Finish the current change end to end so it is ready to merge - verify it in the running app, run the project's full checks, get an independent review, then commit, push and open a pull request. Use only when the user types /go.
disable-model-invocation: true
argument-hint: "[extra focus]"
---

# Go

## Context
- Branch: !`git branch --show-current`
- Uncommitted changes: !`git status --short`
- Commits ahead of the default branch: !`git log --oneline @{upstream}..HEAD 2>/dev/null || git log --oneline -5`

## Goal
When the user comes back, the change works in the real app, passes the same checks as CI, has been reviewed and sits in an open pull request.

## Constraints
- Verify behavior in the running app, not only through tests: a browser (Playwright, Chrome DevTools) for UI, the CLI or an HTTP call otherwise, using the dev-server commands from the project's `AGENTS.md` or `CLAUDE.md`.
- Run the project's full check command (the one CI runs, such as `validate`); fix each failure from its root cause, and stop and report after two failed attempts at the same failure.
- Get an independent review: the project's reviewer subagent when one exists, otherwise a fresh subagent given only the diff; fix or answer every blocker and major finding.
- Create a branch first when on the default branch.
- Commit with the `commit` skill and open the pull request with the project's `.github/pull_request_template.md`, or `~/.agents/templates/pull_request_template.md` when it has none; the confirmation rules for commit and push still apply.
- Apply the extra focus passed as argument, if any.

## Report
- Pass or fail for each step (app check, full checks, review), with only the failing lines.
- Review findings fixed or answered.
- Pull request link.

## Gotchas
- A passing typecheck or unit test is not proof the feature works; open it.
- When the user's dev server holds the default port, run the app check and E2E on another port instead of stopping it.
