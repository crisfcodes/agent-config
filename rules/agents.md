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
- Ensure the first heading holds one status from a fixed set of uppercase values (`APPROVED`, `APPROVED_WITH_MINOR`, `CHANGES_REQUIRED`, `DONE`, `PARTIAL`, `BLOCKED`, `NO_CHANGES`), never prose.
- Ensure each finding or change is one line of fixed fields separated by ` | `, ending with `owner: <subagent>` for the subagent that owns the next step.
- Ensure the output lists every changed file and every check result, separating a check that fails (`fail`) from one that could not run (`error`), because what is left out does not exist for the next step.
- Ensure tool failures, skipped files and unverified facts go under a `### Not verified` heading instead of being dropped.
- Ensure criteria are measurable (a rule file, a threshold, a check) instead of subjective ("important issues").
- Do not wrap the reply in a code fence.

## Recommended Rules
- Prefer `haiku` for simple lookups over `sonnet`, so that cost matches the task.
- Prefer leaving optional fields (`maxTurns`, `skills`, `permissionMode`, `color`) unset when their defaults fit, so that the frontmatter stays short.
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
```markdown
---
name: security-reviewer
description: Reviews changes for security vulnerabilities. Use proactively after changes to external URLs, raw HTML rendering, environment variables or CI workflows.
tools: Read, Grep, Glob, Bash
model: sonnet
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
Reply in English, under 40 lines and at most 10 findings, following this exact structure:

### Verdict
CHANGES_REQUIRED

### Findings
- high | `src/pages/post.astro:12` | `set:html` renders unescaped user input. | Render it as text. | owner: code-writer

### Checks
- pnpm audit: pass

### Not verified
None
```
- Invalid: a persona with `emoji`, `vibe`, `## 🧠 Your Identity & Memory` and 300 lines of general knowledge, because it spends tokens without changing the result.

## Exceptions
- Subagent with no command that checks its result: `## Verify` is omitted.
- Subagent with no project-specific checks: `## Checklist` is omitted.
- Subagent whose checklist lists kinds of output (test types, documentation types): `## Checklist` is named after them (`## Test types`).
- Coordinator subagent: `## Checklist` is replaced by `## Flow`, as numbered steps naming the subagent of each step and the limit of repeated cycles; it passes each subagent only the lines it owns, verbatim, runs dependent steps one after another and independent ones in parallel, and asks once for the template again when a reply does not follow it.
- Global subagent (`~/.claude/agents`): the opening line names the kind of project instead of one project.
