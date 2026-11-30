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
- Applies to all frontend and backend source code.
- Excludes how individual statements, names and types are written: see `coding.md`.

## Mandatory Rules

### Shared
- Ensure each module, class, component and function has a single responsibility (Separation of Concerns, Single Responsibility).
- Ensure each piece of data or configuration has a single source of truth, from which other values are derived.
- Ensure modules depend on abstractions at their boundaries, so implementations can change without touching callers.
- Ensure objects talk only to their direct collaborators (Law of Demeter), without call chains such as `order.getCustomer().getAddress().getCity()`.
- Ensure dependencies point inward, from UI and infrastructure toward business logic.

### Frontend
- Ensure components are presentational, receiving data and callbacks through props or hooks.
- Ensure larger components are built by composing smaller ones that each do one thing, so that they are easy to test and maintain.
- Ensure a list and its item are separate components (`UserList`, `UserItem`), so that the list only iterates and the item only renders one element.
- Ensure the empty, loading and error states of a list are separate components.
- Ensure business logic lives in hooks or services.
- Ensure component logic lives in a hook named `use{Subject}` (`useUsers`), separate from what the component renders.
- Ensure state is lifted to the closest common parent when several components need it.

### Backend
- Ensure code follows the project's layering (controller → service → repository).
- Ensure API boundaries use DTOs.

## Recommended Rules

### Shared
- Prefer composition over inheritance.
- Prefer extending behavior with new code over modifying stable code (Open/Closed).
- Prefer subtypes that can replace their base type without changing its behavior (Liskov Substitution).
- Prefer small, client-specific interfaces over large general ones (Interface Segregation).

### Frontend
- Prefer `children` over many configuration props, so that components are composed.
- Prefer the default folders (`components/` presentation, `hooks/` reusable logic, `services/` data access, `types/` types, `constants/` shared values) when the repository has no structure of its own.

## Restrictions and Prohibitions

### Shared
- Do not create circular dependencies between modules; extract the shared part into its own module.
- Do not add abstractions or extension points for hypothetical needs (YAGNI); build what the task requires.

### Frontend
- Do not put data fetching or business rules in presentational components; move them to a hook or service.

### Backend
- Do not put business logic in controllers; move it to a service.
- Do not expose JPA entities in the API; map them to DTOs.
