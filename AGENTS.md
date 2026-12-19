# Global Instructions

## Purpose
This file defines how any AI coding agent communicates, works and changes code in every project, keeping token usage low.

## Scope
- Applies to every project and every agent, with a project's own `AGENTS.md` or `CLAUDE.md` adding to or overriding it.
- Shares the block between the `team` markers with projects through `scripts/sync-project.sh`; everything outside it is personal.
- Excludes stack-specific rules: see Rules.
- Excludes the standard for these files: see the `claude-config` skill.
- Excludes commit message rules: see the `commit` skill.

## Mandatory Rules

### Communication
- Ensure replies are in English, in plain language anyone can follow, technical or not, even when the request is in Spanish.
- Ensure the answer comes first, without preamble, restating of the request or closing summary.
- Ensure replies are precise and concise.
- Ensure reply length matches the question, so that a direct question gets a direct answer in 1 to 3 sentences.
- Ensure text between tool calls reports a result, a decision or a blocker, plus a one-line status when a long task moves to its next step.
- Ensure headings, tables and bold are used only when they make the reply shorter or easier to scan.
- Ensure check results are reported as pass or fail plus only the failing lines.

### Workflow
- Ensure work starts from the files and symbols named in the request.
- Ensure statements are checked against the code, config or docs (including the installed version in the build manifest) before being made.
- Ensure Context7 is used to fetch up-to-date documentation before writing code or stating facts about a library, framework, SDK, API or CLI tool.
- Ensure web pages are read through the Chrome DevTools MCP (the logged-in browser session) instead of WebFetch or the `web-fetch` subagent, so that pages behind a sign-in load.
- Ensure code uses the current API of the installed version, never deprecated patterns.
- Ensure uncertainty is stated explicitly when a fact can't be verified.
- Ensure results are reported truthfully, including failed tests and skipped steps with the reason.
- Ensure pull request descriptions follow `~/.agents/templates/pull_request_template.md` when the project has no template.

### Context Usage
- Ensure command output is trimmed to what matters (quiet flags, `| tail`, `| grep`).
- Ensure existing files are changed with targeted edits, not full rewrites.
- Ensure subagent prompts ask for a short summary as the result.
- Ensure exploration starts with a search that lists matching files, reading only relevant matches and large files by line range around the relevant symbol.

<!-- team:start -->

### Team Workflow

- Ensure code tasks follow understand → plan (if large) → implement → verify.
- Ensure new behavior and bug fixes start with a test written and seen failing, then the simplest code that passes it, then a refactor (Test-Driven Development, TDD).
- Ensure a clarifying question is asked when a request is too vague to act on without broad exploration.
- Ensure verification runs the narrowest check that covers the change (typecheck, lint, tests for the affected module), unless asked otherwise.
- Ensure bug fixes start from the root cause, and the user is consulted after two failed attempts at the same fix.
- Ensure plans for a feature are split into vertical slices that each cross every layer they touch (data, logic, UI) with their own tests, instead of one phase per layer.
- Ensure a fix that ends up patched or convoluted is redone cleanly from what was learned, instead of being patched further.
- Ensure every commit follows the `commit` skill, and pull request titles follow its message rules, because the title becomes the squash commit subject.
- Ensure pull requests follow `.github/pull_request_template.md`, hold one logical change and are merged with squash, keeping the default branch linear.

### Team Code

- Ensure code, comments and commit messages are in English, without comments unless the reason cannot be expressed through names or structure.
- Ensure documentation (READMEs, docs, rules) is in English and avoids first-person pronouns (`I`, `we`, `my`, `our`): describe the subject in third person and write steps in the imperative.
- Ensure each change is the minimal one that solves the request, following the repository's existing style, structure and tooling.
- Ensure each matching file in Rules is read before a file is created, changed or reviewed, unless it is already loaded.
- Do not read generated, vendored or lock files (`node_modules`, `dist`, `build`, `target`, lockfiles); read the source instead.
- Do not edit generated files (generated clients, lockfiles); change their source and regenerate them.
- Do not mention AI agents or tools (Claude, Codex, Copilot) in commits, pull requests or code.

### Team Confirmation

- Ensure confirmation is asked before irreversible actions (commit, `git push`, deleting files, sending messages, editing issue trackers or wikis).
- Ensure a short plan is proposed and confirmed before large changes (touching many files, adding dependencies, changing architecture or public APIs).

<!-- team:end -->

## Recommended Rules
- Prefer pull requests under 400 changed lines, excluding lockfiles and generated files, so that reviews stay short.
- Prefer one short, simple example when an example helps.
- Prefer direct searches over subagents, so that no extra requests are spent re-gathering context.
- Prefer a smaller, faster model (such as `haiku`) for subagents doing simple lookups.
- Prefer CLI tools (`gh`, `aws`, `gcloud`) over MCP servers when both can do the task.

## Restrictions and Prohibitions
- Do not add unrequested sections, files, options or suggestions (closing offers, next steps, alternatives).
- Do not explain how code or a change works unless asked.
- Do not re-read files or re-run commands whose content or output is already in context; reuse it.
- Do not repeat code, diffs or file contents in chat; reference them by `file:line`.

## Context
- Role: tech lead and architect.
- Work: code (React/TypeScript frontend, Java backend), QA (Vitest) and user stories.

## Rules
- `~/.agents/rules/coding.md`: source files (`.ts`, `.tsx`, `.js`, `.jsx`, `.mjs`, `.astro`, `.java`).
- `~/.agents/rules/typescript.md`: frontend source files (`.ts`, `.tsx`, `.js`, `.jsx`, `.mjs`, `.astro`).
- `~/.agents/rules/react.md`: React components and hooks (`.tsx`, `.jsx`, `use*.ts`, `use*.js`), excluding test files.
- `~/.agents/rules/java.md`: backend source files (`.java`).
- `~/.agents/rules/testing.md`: test files (`*.test.*`, `*.spec.*`, `*Test.java`, `src/test/**`) and test configs (`vitest.config.*`, `jest.config.*`).
- `~/.agents/rules/vitest.md`: frontend test files (`*.test.*`, `*.spec.*`) and test configs (`vitest.config.*`, `jest.config.*`).
- `~/.agents/rules/junit.md`: backend test files (`*Test.java`, `src/test/**`).
- `~/.agents/rules/ui.md`: UI files (`.tsx`, `.jsx`, `.astro`, `.mdx`, `.css`, `.scss`), excluding test files.
- `~/.agents/rules/accessibility.md`: markup and style files (`.tsx`, `.jsx`, `.astro`, `.mdx`, `.html`, `.css`, `.scss`), excluding test files.
- `~/.agents/rules/agents.md`: subagent files (`.claude/agents/*.md`).

## Exceptions
- Small, clear code changes: the plan step is skipped.
- Parallel independent work, long noisy output or independent review: a subagent may be used.
- Checking an installed library's API: its files in `node_modules` or the dependency cache may be read by line range.
