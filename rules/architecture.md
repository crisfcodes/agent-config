---
paths:
  - "**/*.{ts,tsx,js,jsx,mjs}"
  - "**/*.astro"
  - "**/*.java"
---
# Architecture

## Purpose
This file defines the design principles, layer responsibilities and dependency rules, so that code stays modular, testable and easy to change.

## Scope
- Applies to all source code, regardless of technology.
- Excludes component and hook structure: see `react.md`.
- Excludes backend layering and API boundaries: see `java.md`.
- Excludes how individual statements, names and types are written: see `coding.md`.

## Mandatory Rules
- Ensure each module, class, component and function has a single responsibility (Separation of Concerns, Single Responsibility).
- Ensure each piece of data or configuration has a single source of truth, from which other values are derived.
- Ensure modules depend on abstractions at their boundaries, so implementations can change without touching callers.
- Ensure objects talk only to their direct collaborators (Law of Demeter), without call chains such as `order.getCustomer().getAddress().getCity()`.
- Ensure dependencies point inward, from UI and infrastructure toward business logic.

## Recommended Rules
- Prefer composition over inheritance.
- Prefer extending behavior with new code over modifying stable code (Open/Closed).
- Prefer subtypes that can replace their base type without changing its behavior (Liskov Substitution).
- Prefer small, client-specific interfaces over large general ones (Interface Segregation).

## Restrictions and Prohibitions
- Do not create circular dependencies between modules; extract the shared part into its own module.
- Do not add abstractions or extension points for hypothetical needs (YAGNI); build what the task requires.
