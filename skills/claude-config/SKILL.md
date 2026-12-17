---
name: claude-config
description: Create, update, audit or promote (project → global) Claude Code instruction files (CLAUDE.md, .claude/rules/*.md, skills/*/SKILL.md) at global (~/.claude) or project level, following the shared writing-standard skill plus Claude-specific catalog and rules. Use when creating, reviewing or editing any CLAUDE.md or rules file, setting up Claude for a new repo, or deciding where an instruction belongs.
---

# Claude Config Standard

Global (`~/.claude/`) and project (`<repo>/`, or a parent folder shared by several repos) use the same files, structure and patterns. Only the scope of the content differs:
- Global: personal practices valid in every project.
- Project: only what is specific to that repository or folder, or overrides global.

The format comes from the `writing-standard` skill. This skill adds only what is specific to Claude Code:
- Frontmatter `paths:` loads the file automatically.
- No Traceability or Version and Owner sections: git holds sources and history.
- No index file: `paths:` makes routing automatic.

## Invocation
```
/claude-config [<file>] [global|project]
- FOCUS item        # optional, one per line, free text in any language

/claude-config promote <file>
- rule to move      # the project rule, quoted or described in any language
```

## Steps
1. Load the `writing-standard` skill; apply it together with this skill in every step.
2. Parse the message:
   - `promote` as first token: promote mode (step 9).
   - File: `CLAUDE.md` or a name from the File Catalog. Missing: audit mode (step 7).
   - Scope: `global` or `project`. Missing: `global` when the working directory is `~/.claude`, otherwise `project`.
   - Lines starting with `-` or `*`: FOCUS items. They are free text in any language; never require the user to write them in pattern form.
   - Each FOCUS item that adds or changes a rule: rewrite it in English into the Section Pattern of the section it belongs to, choosing the section from its strength and the file from its topic or technology; split it into several bullets when it holds several ideas.
3. Validate:
   - File not in the catalog: propose the closest catalog file, or ask for its purpose and stop.
   - FOCUS item that breaks the standard (initiative-specific content, procedure, duplicate of another file): say which rule it breaks in one line; keep it unless the user removes it.
4. Read, minimizing tokens:
   - Target file, fully, if it exists.
   - Project scope: the same-name global file, to avoid duplicating it.
   - Project scope: only repository files that confirm facts for the file (e.g., `package.json` for a technology file, lint configs for `coding.md`, test configs for `testing.md`, top-level folder listing for `CLAUDE.md`).
   - Global scope: no repository scan.
   - Do not echo file contents in chat.
5. Write the target file:
   - Apply the writing standard plus the Claude Additions below.
   - Merge with existing content, don't append; apply Content Preservation.
   - Include new facts only when confirmed by repository files or FOCUS items.
   - Verify every `paths` glob matches existing files (project scope).
6. Check before finishing: line targets, no content duplicated across files or levels, no placeholder syntax left, frontmatter parses.
7. Audit mode: check every existing file at the scope against the standard, bullet by bullet against Section Patterns; report deviations per file; do not edit.
8. Report in chat, max 10 lines: file created or updated, bullets added (each FOCUS item → final bullet), bullets rewritten, statements relocated, duplicates removed (and where they live), content owned by another file, unconfirmed facts left out.
9. Promote mode (project → global), only when the user asks:
   1. Find the rule in `<repo>/CLAUDE.md` or `<repo>/.claude/rules/<file>`; ambiguous or missing: show the candidates and stop.
   2. Generalize it: remove repository-specific names, paths and versions without changing its meaning. If it only makes sense for this repository, say why and stop.
   3. Read the same-name global file; create it from the Standard Structure when missing (catalog files only, with typical `paths`).
   4. Check the global file for an equivalent or contradicting rule: equivalent, keep the global one; contradicting, show both and ask which wins.
   5. Add the rule to the matching section and subsection of the global file, following Section Patterns.
   6. Remove the rule from the project file; keep any repository-specific part that still applies, marked `Overrides global:` if it contradicts the new global rule.
   7. Report: the original project bullet, the new global bullet, and what stayed in the project file.

## Where Each Instruction Goes

| Instruction | Location |
|---|---|
| Applies to every task | `CLAUDE.md` |
| Applies only to one technology (`react`, `java`) | `rules/<technology>.md` with that technology's `paths:` |
| Applies to every technology it covers, about one topic (`coding`, `testing`, `accessibility`) | `rules/<topic>.md` with the `paths:` of the technologies it covers |
| Applies only to one folder of a project | `AGENTS.md` or `CLAUDE.md` inside that folder (projects only) |
| Multi-step procedure (create ticket, deploy, review) | `skills/<name>/SKILL.md` |
| Specialized task in isolated context | `agents/<name>.md` |
| Must be enforced, not just suggested | `settings.json` (permissions, hooks) |
| Personal, not committed (project only) | `CLAUDE.local.md` (gitignored) |

Every file in `rules/` has `paths:`. Anything that must always load goes in `CLAUDE.md`.

## File Catalog

### Naming Convention
- Keep `rules/` flat: one file is either one topic or one technology, never a subfolder.
- Name each rules file after one lowercase English noun that answers "rules about what?": a topic (`testing`) or a technology (`react`).
- Do not add stack suffixes (`-frontend`, `-backend`) or stack subsections (`Shared`, `Frontend`, `Backend`); a rule of one technology goes in that technology's file.
- Do not add type suffixes (`-policy`, `-standards`, `-rules`, `-guidelines`); rule strength comes from the Mandatory, Recommended and Restrictions sections.
- Do not create a file outside this catalog; propose a new catalog entry first.

### Files
Topics are a closed list; technology files are open (one per technology the team uses, such as `typescript`, `react`, `java`, `vitest`, `junit`). Create a file only when it has content.

| File | Covers | Typical `paths` |
|---|---|---|
| `CLAUDE.md` | Always-on rules, plus Context and Commands | none (always loaded) |
| `coding.md` | Names, conditions, types, errors, comments, components | source files |
| `testing.md` | Test levels, naming, structure, test data, mocks | source files + test configs |
| `ui.md` | Design system, components, layout, UI copy | `**/*.{tsx,jsx,css,scss}` |
| `accessibility.md` | Accessibility (WCAG 2.2 AA) and semantic HTML | `**/*.{tsx,jsx,html,css,scss}` |
| `security.md` | Auth, secrets, input validation, PII | source + config files |
| `config.md` | Config files, env vars, profiles, feature flags | `**/application*.{yml,yaml,properties}`, `**/.env*`, `**/next.config.*` |
| `infrastructure.md` | Docker, Kubernetes, CI/CD, observability | `**/Dockerfile*`, `**/.github/workflows/**`, `**/{k8s,helm}/**` |
| `agents.md` | Subagent frontmatter, body structure and content | `**/.claude/agents/*.md` |
| `domain.md` (project only) | Business vocabulary, entities, invariants | domain packages or folders |
| `<technology>.md` | Language, framework or tool rules: stack choice, code, structure, tests | only that technology's files |

Global rules live in `~/.claude/rules/`; project rules in `<repo>/.claude/rules/`.

### Topic and Technology Files
- A topic file holds only what is true in every technology it covers (`coding`: all; `accessibility`: web only); its Scope points to each technology file with `Excludes`.
- A technology file holds every rule of that technology and points to the topic files with `Excludes`.
- Add a technology by creating `<technology>.md` with its own `paths`, and add its extensions to the `paths` of the topic files that apply.
- Keep test files out of non-test rules with a last `paths` pattern `"!**/*.{test,spec}.{ts,tsx,js,jsx}"` (UI, accessibility and React rules), so that they do not load when a test is edited.
- Split a technology file that exceeds the line target by sub-technology (`react.md` → `react.md` + `nextjs.md`).

## Claude Additions

### Structure
- Frontmatter: `paths:` list (rules files only); `CLAUDE.md` has no frontmatter.
- File-specific sections of `CLAUDE.md`: `## Context`, then `## Commands` in projects, then `## Rules` when the file indexes its rules files for agents that do not load `paths:`.
- No closing sections.
- Line targets: global `CLAUDE.md` < 70 lines, project `CLAUDE.md` < 150 lines, rules file < 120 lines.

### Section Patterns
| Section | Pattern |
|---|---|
| Context | `<Term>: <description>.` |
| Commands | ``<Purpose>: `<command>`.`` |

### Skill Files
- Write `description` as a trigger for the model ("Use when…"), with the key use case first.
- Set `disable-model-invocation: true` when the skill has outward effects (push, pull request, messages) and must start only from `/name`.
- Set `context: fork` when only the final result matters and the intermediate tool output would fill the main context.
- Inject live data with `` !`command` `` lines instead of asking the model to run them.
- Give goals and constraints, not step-by-step scripts, and leave out what the model already does by default.
- End with a `## Gotchas` section listing the model's known failure points, and add to it each time the skill fails.
- Put long references, scripts and examples in subfolders of the skill (`references/`, `scripts/`, `examples/`) and point to them from `SKILL.md`.

### Content Rules
1. Project rules that contradict global start the bullet text with `Overrides global:` right after the lead (e.g., `Ensure Overrides global: ...`).
2. Emphasis (`IMPORTANT`) only for rules Claude keeps breaking.
3. No `@imports` to save tokens: they load in full.
4. Exact duplicates of another file or level are removed and listed in the report.
