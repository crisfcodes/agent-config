---
paths:
  - "**/*.{ts,tsx,js,jsx,mjs}"
  - "**/*.astro"
---
# TypeScript

## Purpose
This file defines how TypeScript code is written and which language stack frontend projects use, so that code is strictly typed, predictable and easy to read.

## Scope
- Applies to TypeScript and JavaScript source code, regardless of framework or runtime.
- Excludes rules shared with every language: see `coding.md`.
- Excludes component and hook rules: see `react.md`.
- Excludes layer rules: see `architecture.md`.

## Mandatory Rules
- Ensure frontend code uses TypeScript.
- Ensure code compiles under TypeScript `strict` mode, including `strictNullChecks`.
- Ensure every value has a strict, explicit type, including function return types, props and API responses.
- Ensure types are declared with `type` aliases.
- Ensure imports with only types use `import type` (`import type { X }`).
- Ensure imports that mix types and values from one module use inline `type` (`import { type X, y }`).
- Ensure exported code whose contract is not clear from its name and types has a JSDoc comment.
- Ensure null and undefined are handled with `?.`, `??` or type guards.
- Ensure data that must not change is typed as read-only (`readonly` fields, `ReadonlyArray`, `Readonly<T>`).
- Ensure exported objects that must match a framework contract use `satisfies`.
- Ensure `null` means an explicit absence of value in local state and API responses, and `undefined` means an optional or omitted field.
- Ensure functions, components and hooks are defined as arrow functions assigned to a `const`, with an explicit return type (`const Card = (props: CardProps): ReactElement => {}`, `const useBounds = (element: Element): Bounds => {}`), so that definitions are consistent across the code.
- Ensure multi-line methods of an object literal use the method shorthand (`getUser(id: string): User {}`).

## Recommended Rules
- Prefer utility types (`Partial`, `Pick`, `Omit`, `Readonly`, `Record`) over redefining similar types.
- Prefer type guards or the project's schema validation over assumptions when narrowing `unknown` data.
- Prefer native syntax (`?.`, `??`, `structuredClone()`) over utility-library helpers.
- Prefer the generic array types (`Array<T>`, `ReadonlyArray<T>`) over `T[]`, so that union types read without precedence mistakes.
- Prefer named exports over default exports.

## Restrictions and Prohibitions
- Do not use `any`; use a precise type, a generic or `unknown` with narrowing.
- Do not cast with `as` or the non-null `!`; type the value strictly or narrow it with a type guard.
- Do not declare types with `interface`; use `type`.
- Do not repeat types in JSDoc (`@param {string}`), because TypeScript already declares them.
- Do not define functions with the `function` keyword; use an arrow function assigned to a `const`.
- Do not import whole modules (`import * as`); import only the members you use.
- Do not mix `null` and `undefined` for the same meaning within one API.
- Do not disable type or lint checks inline (`@ts-ignore`, `eslint-disable`); fix the cause.

## Exceptions
- `as const`: may be used, because it narrows a literal instead of casting it.
- Test files that pass invalid input on purpose: `@ts-expect-error` with a reason applies.
- Library type augmentation that needs declaration merging: `interface` may be used.
- Framework contracts that require a default export (pages, config files, stories): a default export applies.
- Generator functions and function overloads: the `function` keyword applies, because arrow functions cannot express them.
- Methods of an object literal: the method shorthand applies instead of an arrow function assigned to a `const`.
