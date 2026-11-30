---
paths:
  - "**/*.{tsx,jsx}"
  - "**/*.{astro,mdx}"
  - "**/*.{css,scss}"
---
# UI

## Purpose
This file defines the user interface design rules, so that every screen is consistent and responsive.

## Scope
- Applies to frontend user interfaces only.
- Excludes accessibility and semantic HTML rules: see `accessibility.md`.

## Mandatory Rules
- Ensure existing project components and the design system are reused before creating new ones.
- Ensure layouts are responsive and mobile-first.
- Ensure data-driven UI handles loading, empty and error states.

## Restrictions and Prohibitions
- Do not hardcode colors, spacing or fonts; use the project's theme tokens, variables or Tailwind config.
