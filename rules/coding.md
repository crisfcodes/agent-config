---
paths:
  - "**/*.{ts,tsx,js,jsx,mjs}"
  - "**/*.astro"
  - "**/*.java"
---
# Coding

## Purpose
This file defines how code is written and designed in any stack (names, conditions, errors, comments and design principles), so that code is readable, modular and efficient in every project.

## Scope
- Applies to all source code, regardless of technology.
- Excludes language-specific code rules: see `typescript.md`, `react.md` and `java.md`.
- Excludes test code rules: see `testing.md`.

## Mandatory Rules
- Ensure code is easy to read and understand at first glance.
- Ensure code avoids unnecessary work (repeated computation, extra renders, extra queries or calls).
- Ensure names are as short as possible, using one word when it is clear and extra words only when they add meaning.
- Ensure boolean variables and properties start with `is`, `has`, `can` or `should`.
- Ensure function names follow verb + subject and state what the function does (`getMessages`).
- Ensure functions use early returns to exit on invalid or trivial cases first (Fail Fast).
- Ensure complex conditions are assigned to a named boolean variable before the `if`.
- Ensure conditions and ternaries use the positive form (`if (isReady)`, `a === b`) instead of the negated one (`if (!isReady)`, `a !== b`), except guard clauses that return early, filter predicates (`items.filter(item => item.id !== id)`) and checks with no positive form (`!Array.isArray(value)`, `!(key in object)`).
- Ensure conditions are flat, using early returns instead of nested `if` blocks or `else`.
- Ensure data is treated as immutable, creating new values instead of mutating existing ones.
- Ensure logic repeated a third time is extracted into a shared function (DRY).
- Ensure exceptions are handled at the boundary, logged with context and returned to the caller as clear messages.
- Ensure external input is validated at the boundary (API request, form, env).
- Ensure inline comments explain why, not what, in one short line when possible.
- Ensure inline comments start with `NOTE:`.
- Ensure each module, class, component and function has a single responsibility (Separation of Concerns, Single Responsibility).
- Ensure each piece of data or configuration has a single source of truth, from which other values are derived.
- Ensure modules depend on abstractions at their boundaries, so implementations can change without touching callers.
- Ensure objects talk only to their direct collaborators (Law of Demeter), without call chains such as `order.getCustomer().getAddress().getCity()`.
- Ensure dependencies point inward, from UI and infrastructure toward business logic.

## Recommended Rules
- Prefer simple, explicit code over clever code (KISS, least surprise).
- Prefer pure functions over functions with side effects, so that code is predictable and easy to test.
- Prefer small, single-purpose functions over large multi-purpose ones.
- Prefer duplicating code once over a premature abstraction, so that the abstraction is based on two real cases (WET).
- Prefer composition over inheritance.
- Prefer extending behavior with new code over modifying stable code (Open/Closed).
- Prefer subtypes that can replace their base type without changing its behavior (Liskov Substitution).
- Prefer small, client-specific interfaces over large general ones (Interface Segregation).

## Restrictions and Prohibitions
- Do not swallow exceptions or fail silently; handle them at the boundary or raise an explicit error.
- Do not both log and throw the same failure; do one, where the business context is.
- Do not use magic numbers or strings; use named constants.
- Do not use nested ternaries; use early returns, `if` statements or a lookup object.
- Do not repeat in an identifier (variable, property, method) what its type or enclosing module already says (`user.userName` → `user.name`).
- Do not abbreviate names; use whole words.
- Do not hardcode config or secrets; read them from environment or config files.
- Do not write comments that restate what the code does; rename or simplify the code instead.
- Do not leave commented-out code; delete it.
- Do not leave `TODO`, `FIXME` or `XXX` markers in production code; fix the issue or track it in a ticket.
- Do not leave debug output (`console.log`, `System.out`); use the project logger.
- Do not add test-only branches to production code (routes, query parameters, environment values); keep that setup in the test harness (helpers, fixtures, seed helpers).
- Do not create circular dependencies between modules; extract the shared part into its own module.
- Do not add abstractions or extension points for hypothetical needs (YAGNI); build what the task requires.

## Examples
- Valid: a complex condition named with a boolean variable.
```ts
const canCheckout = cart.items.length > 0 && user.isVerified && !store.isClosed;

if (canCheckout) {
  checkout(cart);
}
```
- Invalid: the same condition written inline, because the reader must decode it to know what it checks.
```ts
if (cart.items.length > 0 && user.isVerified && !store.isClosed) {
  checkout(cart);
}
```
- Valid: a tagged comment that explains why.
```ts
// NOTE: the API returns prices in cents, so convert before display.
const price = toCurrency(amount / 100);
```
- Invalid: an untagged comment that restates what the code does.
```ts
// divide amount by 100
const price = toCurrency(amount / 100);
```

## Exceptions
- Well-known abbreviations (`id`, `url`, `dto`): may be used instead of full names.
- Tool directives (`@ts-expect-error`, lint suppressions): no `NOTE:` tag applies.
- Functions that return a boolean: a name that reads naturally inside a condition applies (`if (fileExists())`).
