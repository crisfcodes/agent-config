---
name: writing-standard
description: Shared writing standard (structure, section patterns, writing patterns, content and preservation rules) for instruction and context files. Load only when another skill asks for it, such as claude-config.
---

# Writing Standard

Single source of the format shared by instruction and context files (`claude-config` skill and any other skill that writes them), so that every file looks the same.
- This skill holds only what those skills share.
- Each tool skill adds only its own frontmatter, extra sections, extra pattern rows, file catalog and steps.
- Change the shared format here, never in a tool skill.

## Standard Structure
Every file uses these sections, in this order, with these exact headings. Omit a section only when it has no content, unless the tool skill marks it as always present.

1. Frontmatter (field defined by the tool skill)
2. `# <File title>`
3. `## Purpose`
4. `## Scope`
5. `## Mandatory Rules`
6. `## Recommended Rules`
7. `## Restrictions and Prohibitions`
8. File-specific sections, if any
9. `## Examples`
10. `## Exceptions`
11. Closing sections defined by the tool skill, if any

Subsections:
- Group by topic with `### <Topic>` when a section has more than one topic (e.g., `### Naming`, `### Logging`).
- Split by audience with `Shared`, `Backend`, `Frontend`, always as real headings (`###` without topics, `####` under a topic), always in that order; never as plain text lines or labels such as `(backend)`.
- A subsection holds one kind of content only: rules, reference facts, a table, a procedure or a code block (such as a folder tree).

## Section Patterns
Strict: every line in a section matches its pattern exactly, with the same lead, in every file.
- Only the clauses shown are allowed; `[...]` marks an optional clause that exists to preserve content, and no other clause type may be added (no `except ...`, `, extracting ...`, `; say so ...`).
- A statement that needs another clause is split into two bullets, or moved to the section whose pattern fits (e.g., an exception to a rule goes to Exceptions as `<Case>: ...`).
- Lists of examples inside a rule go in parentheses, never after a colon.
- Purpose is one plain sentence, not a bullet; every other section uses bullets.

| Section | Pattern |
|---|---|
| Purpose | `This file defines <what>[, so that <outcome>].` |
| Scope | `- Applies to <element>[, <emphasis or condition>].` first, then `- Excludes <element>: see <file>.` |
| Mandatory Rules (rules) | `Ensure <subject> <action>[, <reason or condition>].` |
| Mandatory Rules (reference facts) | `<Term>: <description>.` |
| Recommended Rules | `Prefer <option>[ over <alternative>][ when <condition>][, so that <benefit>].` |
| Restrictions and Prohibitions | `Do not <action>[; <what to do instead>][, because <reason>].` |
| Examples | `Valid: <description>.` / `Invalid: <description>[, because <reason>].`, each followed by a short code block only when the example is code; Invalid right after its Valid |
| Exceptions | `<Case>: <what applies instead>[, when <condition>].` |

## Writing Patterns
Repeated sentence patterns let readers scan a list instead of reading it.

General rules:
1. Every bullet follows a pattern, and every bullet in the same list starts with the same lead.
2. One idea per bullet, in one sentence where possible.
3. Same word for the same concept everywhere; no synonyms.
4. Parallel headings: headings at the same level share the same grammatical form.
5. Use a table for 3+ items compared across 2+ attributes; a list otherwise. The first column is the key the reader scans for.
6. Plain language: short sentences, common words, acronyms expanded on first use.
7. The strength of a statement is visible from its lead: `Ensure` (mandatory), `Do not` (prohibited), `Prefer` (recommended), `<Case>:` (exception).
8. Separate a term from its description with a colon, never a hyphen, en dash or em dash.
9. Bold only for the term being defined or labeled.
10. Nested bullets only for `<term>: <description>` lists; never nest rules.
11. Apply patterns silently: files never describe, name or explain a pattern, and never contain placeholder syntax such as `<term>` or `<action>`. Naming templates that are real conventions use braces (e.g., `com.ba.nx.{layer}.{service_name}`, `should {expected result} when {condition}`).
12. English only.

Pattern selection order:
1. Section Patterns, for every standard section.
2. Section pattern rows added by the tool skill.
3. The pattern an existing sibling or reference file uses consistently for the same kind of content.
4. A matching pattern from the Pattern Library.
5. A new pattern derived from the content, as simple as the library patterns, applied to every bullet of that list and mentioned only in the report. Never force a pattern that makes a sentence harder to understand or changes its meaning.

Pattern Library (file-specific sections; placeholders show structure only):
| Content type | Pattern |
|---|---|
| Reference fact | `<Term>: <description>.` |
| Term definition | `Use the term <term> to refer to <definition>.` |
| Concept distinction | `<A> is not <B>: <difference>.` |
| Invariant | `Ensure <subject> <action>.` |
| Approved technology | Table with `Concern` and `Technology` columns, or `Use <technology> <version> for <purpose>.` |
| Prohibited technology | `Do not use <technology>; use <alternative>.` |
| Layer responsibility | `<Layer>: <responsibility>.` |
| Allowed call | `<Caller> may call <callee> through <mechanism>.` |
| Forbidden call | `Do not call <callee> from <caller>.` |
| Ownership | `<Service> owns <data or capability>.` |
| Code location | `<Kind of code> lives in <path>.` |
| Environment | `<Environment>: <purpose>[, <setting>].` |
| Configuration | `<Setting> is defined in <source> and overridden through <mechanism>.` |
| Command | ``<Purpose>: `<command>`.`` |
| Test scope | `<Test level> covers <scope>.` |
| Procedure step | `<n>. <Imperative verb> <object>[, <detail>].` |
| Decision | Fixed fields in this order: `Decision`, `Context`, `Rationale`, `Status` |

## Content Rules
1. Curated, not exhaustive: include a rule only if it changes how output is produced or validated.
2. Concrete and verifiable: if a human would not follow a rule reliably, rewrite it naming the tool, threshold or pattern.
3. Stable guidance only: no tickets, plans, PRDs, epics or in-progress designs.
4. One home per fact: no duplication across files or levels; use Scope `Excludes` to point to the owner.
5. Canonical definitions: state explicit distinctions between similar concepts.
6. Compact: keep files short, because oversized context degrades agent output.

## Content Preservation (when rewriting)
1. Do not drop, add, soften or merge meaning; every value, qualifier, condition, reason, example and list item survives, using the optional clauses of the pattern.
2. Keep each statement's strength: `must`/`required`/`always` → `Ensure`; `should`/`recommended`/`prefer` → `Prefer`; `must not`/`never`/`no` → `Do not`; `may`/`can` in a special case → `<Case>:` in Exceptions.
3. A statement that fits no pattern of its section moves to the section of the same file whose pattern fits; never delete it.
4. Merge two statements only when equivalent and no qualifier is lost; otherwise keep both and list them in the report.
5. Content owned by another file stays and is listed in the report; do not move it across files without asking.
