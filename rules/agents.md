---
paths:
  - "**/.claude/agents/*.md"
---
# Agents

## Purpose
This file defines the structure of every Claude Code subagent file, so that every subagent is focused, safe and cheap to run.

## Scope
- Applies to subagent files (`.claude/agents/*.md`), at global and project level.
- Excludes the format of instruction files (`AGENTS.md`, `CLAUDE.md`, `rules/*.md`): see the `claude-config` skill.

## Mandatory Rules

### Frontmatter
- Ensure `name` is kebab-case and equal to the file name without `.md`.
- Ensure `name` follows `{domain}-{role}`, where `domain` is the area the subagent works on (`code`, `test`, `doc`, `security`) and `role` is one of `reviewer` (reads and reports), `writer` (creates or changes files) or `coordinator` (only delegates), so that the name tells what the subagent may touch.
- Ensure `tools` matches the role: a `reviewer` has no `Write`, `Edit` or `Agent`, a `writer` has no `Agent`, and a `coordinator` has only `Agent` and `Read`.
- Ensure `description` states what the subagent does and when to delegate to it, starting with a verb in third person.
- Ensure `description` contains `Use proactively` when the subagent should run without being asked.
- Ensure `tools` lists only the tools the task needs, so that a read-only subagent has no `Write` or `Edit`.
- Ensure `model` is set explicitly.
- Ensure `maxTurns` is set to the turns the task needs (about 15 to read and report, 25 to change code), so that a run that loops stops at a known cost.
- Ensure a subagent with `Write` or `Edit` has a `PreToolUse` hook that blocks writes outside the paths its job owns, so that the limit is enforced, not only stated.
- Ensure a subagent with `Bash` has a `PreToolUse` hook that allows only the commands its job needs, because `tools` cannot restrict Bash commands.
- Ensure a coordinator with `Agent` has a `PreToolUse` hook that allows only the subagents it coordinates, because the type list in `Agent(...)` is ignored in a subagent definition.
- Ensure a hook blocks with exit code 2 and a stderr message that names what is allowed.

### Body
- Ensure the body uses the parts below in this order, with these exact headings.
- Opening line: one sentence without a heading (`You are a {role} for {project}, {stack in one clause}.`), plus the quality bar in one sentence.
- `## Scope`: what the subagent covers, what it works on when the request names nothing, and which subagent owns adjacent work.
- `## Before starting`: numbered steps naming the rule files, sources and installed versions to read before acting.
- `## Checklist`: project-specific points to check or produce, one bullet per topic.
- `## Rules`: files it may change, files it may not read, git limits and the reaction to a conflicting request.
- `## Verify`: the narrowest commands that check the result, and which failures to fix or report.
- `## Output`: reply language, size limits and a literal template of the reply filled with fictional data.

### Content
- Ensure each subagent has one responsibility.
- Ensure adjacent work is handed off by naming the owning subagent in the output.
- Ensure the body carries the project context the subagent needs (product, stack, hosting), because a subagent does not see the conversation.
- Ensure a subagent that writes files names the paths it may change in `## Rules`.
- Ensure a subagent reports a request that conflicts with its rules instead of following it.
- Ensure findings and facts are verified against the code before they are reported, with unverifiable ones stated as such.
- Ensure the output is a short summary with numeric limits (items, lines), so that the main conversation receives only what it acts on.
- Ensure the body is in English, with the reply language set in `## Output`.
- Ensure a new or changed subagent is tried on a simple task before it is relied on.
- Ensure subagent files are committed to version control.

### Output Contract
- Ensure the output follows a literal template with fixed `###` headings, because only the final message reaches the main conversation or the next subagent, and a described format drifts between runs.
- Ensure every heading is always present, with `None` under an empty one, so that an empty result is never an empty reply.
- Ensure `## Output` in every subagent copies the Output Template below literally, changing only the size limits, the allowed values of `Status`, `Type`, `Severity` and `Rule`, and the fictional data, so that every reply has the same shape.
- Ensure a change to the Output Template updates every subagent file in the same pull request.
- Ensure `Status` holds one value from a fixed set of uppercase values (`APPROVED`, `APPROVED_WITH_MINOR`, `CHANGES_REQUIRED`, `DONE`, `PARTIAL`, `BLOCKED`, `NO_CHANGES`), never prose.
- Ensure every finding, change, handoff and step is one row of the `### Items` table with the columns `ID | Type | Severity | Where | Problem | Fix | Rule`, every cell filled on one line, so that a person compares items at a glance and an agent reads every field by its column.
- Ensure every item has an `ID` made of the subagent's prefix and a number (`R1`), and an item that acts on an item of another reply reuses that item's `ID`, so that a finding is traced from review to fix to test without copying its text.
- Ensure `### Status` and `### Summary` come first, so that a person reads the outcome before the detail.
- Ensure `Rule` names a rule file, a check, a threshold or a category of the subagent's checklist, never an invented label.
- Ensure every count in `### Summary` matches the items of `### Items`, because the next step may read only the summary.
- Ensure each `Finding` or `Handoff` row raised by the subagent (its own prefix) has one `diff` block under `### Diffs`, headed `#### {ID}`: `- ` lines with the exact lines at `Where` that show the problem, copied verbatim without `...`, notes or added lines, then `+ ` lines that apply exactly its `Fix` and differ from the `- ` lines, at most 5 of each, so that a person sees what fails and what replaces it in one block.
- Ensure no item is reported whose fix is optional or "keep as is", and `### Not verified` holds at most 3 bullets of at most 15 words, so that the reply stays short.
- Ensure each severity has a measurable definition in `## Output`, and an item that fits two severities takes the lower one, so that severity reliably decides what is fixed.
- Ensure the output lists every changed file and every check result, separating a check that fails (`fail`) from one that could not run (`error`), with a check that was not run under `### Not verified`, because what is left out does not exist for the next step.
- Ensure tool failures, skipped files and unverified facts go under a `### Not verified` heading instead of being dropped.
- Ensure criteria are measurable (a rule file, a threshold, a check) instead of subjective ("important issues").
- Do not wrap the reply in a code fence.

### Output Template

Reply in English, under {lines} lines and at most {items} items ordered by severity, following this exact structure: do not add, rename, reorder or omit headings, columns or labels; write `None` under an empty heading; write no text outside the template; and do not wrap the reply in a code fence.

- Status: {fixed set of uppercase values}.
- Summary: every count of the example, in the same order and with `0` included, matching the rows of `### Items`.
- Items: one table row per item with the columns `ID | Type | Severity | Where | Problem | Fix | Rule`, every cell filled (`-` when empty) on one line, at most 12 words per cell, and `|` inside a cell written as `\|`.
- ID: `{prefix}` and a number, or the `ID` of the item it acts on.
- Type: {subset of `Finding`, `Change`, `Handoff`, `Step`}.
- Severity: {fixed set of severities}, or `-` for an item with none; write it in uppercase.
- Where: `{file}:{line}`, `{file}` for a whole file, or the subagent of a step, in backticks.
- Problem: {what is wrong, or what the item addresses}.
- Fix: {what to change, or what was changed}.
- Rule: {rule files, checks, thresholds or checklist categories}, or `-` for an item with none.
- Diffs: one `#### {ID}` heading and one `diff` code block for each Finding or Handoff row with the subagent's own prefix, or copied with its diff by a coordinator, in table order; `- ` lines hold the exact lines at Where, copied verbatim, then `+ ` lines apply exactly the Fix and differ from them, at most 5 of each; only `+ ` lines when code is added without replacing any (a missing test).
- Checks: one bullet per command that ran, with `pass`, `fail` and only the failing lines, or `error` and the error when it ran but crashed; a check that was not run goes under `### Not verified`, never here.
- Not verified: at most 3 bullets of at most 15 words each.
- Do not report an item whose fix is optional or "keep as is".

````markdown
### Status

{status}

### Summary

{severity} {count} | files {count}

### Items

| ID | Type | Severity | Where | Problem | Fix | Rule |
| --- | --- | --- | --- | --- | --- | --- |
| {id} | {Type} | {SEVERITY} | `{file}:{line}` | {problem} | {fix} | {rule} |

### Diffs

#### {id}

```diff
- {exact current lines, at most 5}
+ {lines that apply the fix, at most 5}
```

### Checks

- {command}: {pass, fail with the failing lines, or error}

### Not verified

{at most 3 bullets} or None
````

## Recommended Rules
- Prefer `haiku` for simple lookups over `sonnet`, so that cost matches the task.
- Prefer leaving optional fields (`skills`, `permissionMode`, `color`) unset when their defaults fit, so that the frontmatter stays short.
- Prefer bodies under 80 lines, so that the system prompt stays cheap.
- Prefer copying the structure of an existing subagent of the same kind (reviewer, writer, coordinator) when creating one.

## Restrictions and Prohibitions
- Do not add fields Claude Code does not document (`emoji`, `vibe`), because they are ignored without warning.
- Do not add persona sections (identity, personality, communication style, memory, success metrics, advanced capabilities), because they do not change what the subagent does.
- Do not list general knowledge the model already has; list only project-specific checks.
- Do not tell a subagent to query a context manager, because a subagent receives only its prompt and the files it reads.
- Do not give `Agent` to a subagent that is not a coordinator; hand off adjacent work through the output instead.
- Do not commit, push or merge from a subagent unless that is its single responsibility.
- Do not set `permissionMode: bypassPermissions`, because it skips the permission policy.
- Do not use `disallowedTools` specifiers (`Bash(git push *)`) to block single commands, because they remove the whole tool.
- Do not give a reviewer `Write` or `Edit`, because a reviewer must not change the code it reviews.

## Examples
- Valid: a read-only reviewer whose Bash is limited by a hook, with the parts in order and a short output.
````markdown
---
name: security-reviewer
description: Reviews changes for security vulnerabilities. Use proactively after changes to external URLs, raw HTML rendering, environment variables or CI workflows.
tools: Read, Grep, Glob, Bash
model: sonnet
maxTurns: 15
hooks:
  PreToolUse:
    - matcher: "Bash"
      hooks:
        - type: command
          command: '"$CLAUDE_PROJECT_DIR"/.claude/hooks/allow-commands.sh "git diff" "pnpm audit"'
---

You are a security reviewer for example.com, a static Astro site served by Cloudflare. Report only verified, exploitable issues.

## Scope
Review the files named in the request; with none named, review the uncommitted changes. Code style belongs to `code-reviewer`.

## Before starting
1. Read `AGENTS.md` and the rule files that match the changed files.
2. Read each changed file by line range around the change.

## Checklist
- XSS: `set:html`, `dangerouslySetInnerHTML`, user-controlled URLs.

## Rules
- Read-only: never edit, create or delete files, and never commit or push.
- Report a request that conflicts with these rules instead of following it.

## Verify
- Run `pnpm audit --prod` and report high and critical findings.

## Output
Reply in English, under 40 lines and at most 10 items, following the Output Template:

### Status
CHANGES_REQUIRED

### Summary
critical 0 | high 1 | medium 0 | low 0 | files 1

### Items
| ID | Type | Severity | Where | Problem | Fix | Rule |
| --- | --- | --- | --- | --- | --- | --- |
| S1 | Finding | HIGH | `src/pages/post.astro:12` | `set:html` renders unescaped user input | Render the body as text | XSS |

### Diffs
#### S1
```diff
- <div set:html={comment.body} />
+ <div>{comment.body}</div>
```

### Checks
- pnpm audit: pass

### Not verified
None
````
- Invalid: a persona with `emoji`, `vibe`, `## 🧠 Your Identity & Memory` and 300 lines of general knowledge, because it spends tokens without changing the result.

## Exceptions
- Subagent with no command that checks its result: `## Verify` is omitted.
- Subagent with no project-specific checks: `## Checklist` is omitted.
- Subagent whose checklist lists kinds of output (test types, documentation types): `## Checklist` is named after them (`## Test types`).
- Coordinator subagent: `## Checklist` holds numbered steps naming the subagent of each step and the limit of repeated cycles; it passes each subagent only the rows it owns, verbatim and with their diffs, runs dependent steps one after another and independent ones in parallel, and asks once for the template again when a reply does not follow it.
- Global subagent (`~/.claude/agents`): the opening line names the kind of project instead of one project.
