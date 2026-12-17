---
name: handoff
description: Write a handoff note that lets a fresh session continue the current work with no memory of this one. Use when the user asks for a handoff, a summary to continue later, or before /clear or /rewind in a long session.
---

# Handoff

## Context
- Uncommitted changes: !`git status --short`
- Recent commits: !`git log --oneline -5`

## Goal
A note a new session can act on right away, printed in chat inside one fenced block so the user can copy it with `/copy`.

## Content
- Objective of the work.
- Decisions taken and why.
- Current state: changed files by path, what works, what fails with the exact error.
- Dead ends already tried, so they are not repeated.
- Next steps, in order, and the command that verifies each one.

## Constraints
- Under 40 lines.
- Reference code by `file:line`; never paste file contents or diffs.
- No narration of how the session went.

## Gotchas
- State whether changes are committed or only in the working tree; a new session cannot tell.
