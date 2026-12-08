---
paths:
  - "**/*.{tsx,jsx}"
  - "**/*.{astro,mdx}"
  - "**/*.{css,scss}"
  - "!**/*.{test,spec}.{ts,tsx,js,jsx}"
---
# UI

## Purpose
This file defines the user interface design rules, so that every screen is consistent and responsive.

## Scope
- Applies to frontend user interfaces only.
- Excludes accessibility and semantic HTML rules: see `accessibility.md`.

## Mandatory Rules

### Tokens
- Ensure design tokens have two layers: palette tokens with fixed values, and role tokens named by purpose that point to palette tokens.
- Ensure every token is defined in one theme file and documented with its use.
- Ensure a missing value is added to the theme as a token before it is used.

### Color
- Ensure every palette (primary, neutral, success, warning, error, info) has the steps 50, 100, 200, 300, 400, 500, 600, 700, 800, 900 and 950, from lightest to darkest.
- Ensure role tokens cover surfaces, text, borders and actions (`surface`, `content`, `outline`, `primary`, `secondary`).
- Ensure every fill role has an `on-` role for the text and icons placed on it (`primary` with `on-primary`).
- Ensure every role with a low-emphasis variant uses a `-container` role with its `on-` role (`error-container` with `on-error-container`).
- Ensure every role token has a light value and a dark value, so that components support both themes without theme-specific styles.
- Ensure the theme follows the system preference by default, with an explicit override (`data-theme`).
- Ensure every `on-` role is checked against its fill in both themes, using the contrast rules of `accessibility.md`.
- Ensure success, warning, error and info colors are used only for their meaning.

### Typography
- Ensure a project uses one font family for headings and display text, one for body and interface text, and one monospace family for code.
- Ensure font sizes come from the type scale of the theme, defined in `rem`, with line heights that are multiples of 4px.
- Ensure every type role (display, h1 to h6, body large, body, body small, label, caption) sets family, size, line height, weight and letter spacing together, as one token or class.
- Ensure heading size decreases from h1 to h6, and each level looks the same on every page.
- Ensure display and large heading roles use a smaller size on small screens.
- Ensure body text is at least 16px with a line height of at least 1.5.
- Ensure long-form text has a line length between 45 and 75 characters.

### Spacing
- Ensure spacing and sizing values are multiples of a 4px base unit.
- Ensure the space inside a component is smaller than or equal to the space around it.
- Ensure related items sit closer together than unrelated items.
- Ensure page gutters and section spacing are tokens that grow with the breakpoint.

### Layout
- Ensure layouts are responsive and mobile-first.
- Ensure breakpoints come from the fixed set of the theme.
- Ensure page content sits in a container with a maximum width.

### Shape and Elevation
- Ensure corner radius values come from the radius scale of the theme, with the same step for the same kind of component.
- Ensure shadows come from the elevation scale of the theme, with higher levels only for elements that float above the page (menus, dialogs).

### Components
- Ensure existing project components and the design system are reused before creating new ones.
- Ensure data-driven UI handles loading, empty and error states.
- Ensure interactive components style the hover, focus, pressed and disabled states.

### Motion
- Ensure every change the user sees (hover, press, focus, content that appears or leaves, expand and collapse, loading, reordering, page change) uses a micro-interaction (a small movement, scale or opacity change), so that the interface responds without abrupt jumps.
- Ensure micro-interactions last between 150 and 300ms with an ease-out curve.
- Ensure animations change only transform and opacity, so that they do not trigger layout.
- Ensure a project uses one animation library for all its animations.
- Ensure a color change between states stays in the same hue and uses a transition.

## Recommended Rules
- Prefer role tokens over palette tokens in components, so that a theme change happens in one place.
- Prefer the spacing steps 4, 8, 12, 16, 24, 32, 48, 64 and 96px over other multiples of 4px.
- Prefer `gap` on the parent over margins on the children, so that components carry no outer spacing.
- Prefer a surface color change or a border over a shadow when separating content.
- Prefer one primary action per view, so that the main action is clear.

## Restrictions and Prohibitions
- Do not hardcode colors, spacing or fonts; use the project's theme tokens, variables or Tailwind config.
- Do not style colors per theme inside components (`dark:` classes); change the role token.
- Do not create a type style outside the type roles; add a role to the theme.
- Do not change the color of text on hover; use a micro-interaction or an underline.
- Do not animate layout properties (width, height, top, left, margin); animate transform and opacity.

## Exceptions
- Border and outline widths: 1px and 2px apply instead of the 4px base unit.
- Font sizes: values outside the 4px base unit apply (0.875rem, 1.125rem), when the line height is a multiple of 4px.
- Content that roles cannot express (an image with a version for each theme): theme-specific styles apply.
- Decorative elements that must look the same in both themes: palette tokens apply.
