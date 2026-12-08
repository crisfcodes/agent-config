---
paths:
  - "**/*.{tsx,jsx}"
  - "**/*.{astro,mdx}"
  - "**/*.html"
  - "**/*.{css,scss}"
  - "!**/*.{test,spec}.{ts,tsx,js,jsx}"
---
# Accessibility

## Purpose
This file defines the accessibility and semantic HTML rules, so that every interface meets WCAG 2.2 AA and works with keyboard and assistive technologies.

## Scope
- Applies to frontend markup, components and styles.
- Excludes design system and layout rules: see `ui.md`.
- Excludes accessible test queries: see `vitest.md`.

## Mandatory Rules

### Semantic HTML
- Ensure each element is the native HTML element for its purpose before any ARIA is added.
- Ensure actions use `<button>` and navigation uses `<a href>`.
- Ensure groups of related items use lists (`<ul>`, `<ol>`, `<dl>`).
- Ensure tabular data uses `<table>` with `<caption>`, `<th>` and `scope`.
- Ensure self-contained content uses `<article>`, and thematic groups use `<section>` with a heading.
- Ensure text meaning uses semantic tags (`<strong>`, `<em>`, `<time>`, `<abbr>`, `<blockquote>`, `<figure>` with `<figcaption>`, `<address>`).

### Page Structure
- Ensure every page has `<header>`, `<main>` and `<footer>` landmarks, with a single `<main>` and `<nav>` for navigation blocks.
- Ensure repeated landmarks of the same type have distinct accessible names (`aria-label`).
- Ensure a "Skip to main content" link is the first focusable element.
- Ensure every page has one descriptive `<h1>`, and headings follow the content hierarchy without skipping levels.
- Ensure every page has a unique, descriptive `<title>`.
- Ensure the `<html>` element has a `lang` attribute.

### Names and Images
- Ensure every interactive element has an accessible name that matches its visible text.
- Ensure icon-only buttons have an `aria-label` or visually hidden text.
- Ensure every image (`<img>` or the framework image component) has an `alt`: empty for decorative images, meaning or function for informative ones.
- Ensure functional SVGs have `role="img"` with `aria-label` or `<title>`, and decorative SVGs have `aria-hidden="true"`.

### Keyboard and Focus
- Ensure every interactive element is reachable and operable with the keyboard.
- Ensure focus order follows the visual and document order.
- Ensure every focusable element has a visible focus indicator that sticky content does not hide.
- Ensure modals trap focus while open, close with `Escape` and return focus to their trigger.
- Ensure composite widgets (tabs, menus, radio groups) follow the WAI-ARIA Authoring Practices keyboard patterns.

### Forms
- Ensure every input has a `<label>` linked with `htmlFor`/`id`.
- Ensure related inputs are grouped with `<fieldset>` and `<legend>`.
- Ensure required fields use the `required` attribute.
- Ensure inputs use the matching `type` and `autocomplete` value (`email`, `tel`, `current-password`, `one-time-code`...).
- Ensure invalid fields set `aria-invalid="true"` and link their hint and error text with `aria-describedby`.
- Ensure error messages say what is wrong and how to fix it.

### Dynamic Content
- Ensure content that updates without a page reload is announced through `aria-live` or the `status`/`alert` roles.

### Visual and Preferences
- Ensure text contrast is at least 4.5:1, and 3:1 for large text and UI components (borders, focus indicators, icons).
- Ensure layouts work at 200% text size and 400% zoom without horizontal scrolling or lost content.
- Ensure animations respect `prefers-reduced-motion`.
- Ensure touch targets are at least 24×24 px.
- Ensure actions that need dragging have a single-pointer alternative.

## Recommended Rules
- Prefer `<dialog>` and `<details>`/`<summary>` over custom modal and disclosure widgets.
- Prefer `aria-live="polite"` over `assertive` when the update is not urgent.
- Prefer touch targets of 44×44 px over the 24×24 px minimum.

## Restrictions and Prohibitions
- Do not use `<div>` or `<span>` with click handlers as buttons or links; use `<button>` or `<a href>`.
- Do not add redundant ARIA (`<button role="button">`, `<ul role="list">`); rely on native semantics.
- Do not use ARIA to patch wrong markup; change the element.
- Do not use `<b>` or `<i>` for meaning; use `<strong>` or `<em>`.
- Do not use tables for layout; use CSS.
- Do not choose a heading level by its visual size; style the correct level with CSS.
- Do not use a positive `tabindex`; fix the DOM order.
- Do not remove focus outlines (`outline: none`) without a visible replacement.
- Do not use `placeholder` as the label; add a `<label>`.
- Do not convey information by color alone; add text, an icon or a pattern.
- Do not use `px` for font sizes; use `rem` or `em`.
- Do not auto-play media or motion longer than 5 seconds without a pause control.
- Do not require cognitive tests (puzzles, transcription) to authenticate; allow paste and password managers.

## Examples
- Valid: a native icon button with an accessible name.
```tsx
<button type="button" aria-label={t('closeDialog')} onClick={close}>
  <CloseIcon aria-hidden="true" />
</button>
```
- Invalid: a clickable `div`, because it is not focusable and is not announced as a button.
```tsx
<div onClick={close}>
  <CloseIcon />
</div>
```
- Valid: an input with its label and error linked.
```tsx
<label htmlFor="email">Email</label>
<input
  id="email"
  type="email"
  autoComplete="email"
  required
  aria-invalid={hasError}
  aria-describedby={hasError ? 'email-error' : undefined}
/>
{hasError && <p id="email-error">Enter an email like name@example.com.</p>}
```

## Exceptions
- Design system components: are assumed accessible, so their internal markup is not changed.
- Third-party embedded content: may fall short of these rules, because it is externally controlled.
