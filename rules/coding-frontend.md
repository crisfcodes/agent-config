---
paths:
  - "**/*.{ts,tsx,js,jsx,mjs}"
  - "**/*.astro"
---
# Coding: Frontend

## Purpose
This file defines how TypeScript and React code is written, so that frontend code is strictly typed, predictable and easy to read.

## Scope
- Applies to frontend source code (TypeScript, React), regardless of framework or state library.
- Excludes rules shared with the backend: see `coding.md`.
- Excludes component architecture and layer rules: see `architecture.md`.

## Mandatory Rules

### TypeScript and React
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
- Ensure components are small, reusable function components.
- Ensure component names are simple nouns that state what the component shows.
- Ensure list components end in `List` and their item components in `Item`, sharing the same subject (`UserList`, `UserItem`).
- Ensure the parts of a component start with the parent's name (`CardHeader`, `CardFooter`).
- Ensure the empty, loading and error states of a list are named subject + `Empty`, `Skeleton` or `Error` (`UserEmpty`, `UserSkeleton`, `UserError`).
- Ensure each component has its own file, named after the component (`Card.tsx`).
- Ensure component props are wrapped in `Readonly` (`type SomeComponentProps = Readonly<ComponentProps>`).
- Ensure component props types are named `{Component}Props` (`CardProps`).
- Ensure a component body follows this order: hook calls, derived values (including `useMemo`), event handlers (including `useCallback`), effects, render (`return`).
- Ensure custom hooks stay in the hook calls block even when they run effects internally, so that the effects block holds only direct `useEffect` and `useLayoutEffect` calls.
- Ensure functions, components and hooks are defined as arrow functions assigned to a `const`, with an explicit return type (`const Card = (props: CardProps): ReactElement => {}`, `const useBounds = (element: Element): Bounds => {}`), so that definitions are consistent across the code.
- Ensure conditional rendering uses a ternary with an explicit `null` (`condition ? <Card /> : null`), never `condition && <Card />`, so that the empty case is explicit.
- Ensure components and callbacks are assigned to a named constant, so they appear by name in stack traces and DevTools.
- Ensure multi-line methods of an object literal use the method shorthand (`getUser(id: string): User {}`).
- Ensure the variable that receives a hook's result carries the hook's name without the `use` prefix (`useBounds()` → `bounds`, `useCartTotal()` → `cartTotal`), so that the variable states what the hook returns.
- Ensure event props are named `on` + verb (`onSelect`).
- Ensure event handler callbacks are named `handle` + verb + subject (`handleOpenSettings`, `handleSubmitForm`), so that handlers are distinct from plain action functions.
- Ensure list items use stable, unique keys from the data.

## Recommended Rules
- Prefer utility types (`Partial`, `Pick`, `Omit`, `Readonly`, `Record`) over redefining similar types.
- Prefer type guards or the project's schema validation over assumptions when narrowing `unknown` data.
- Prefer flat state over deeply nested state, so that updates stay simple and immutable.
- Prefer one-word component names (`Card`, `Avatar`) over longer ones, so that they are easy to read.
- Prefer simple conditional rendering (ternary with `null`, early return, extracted component) over complex logic inside JSX.
- Prefer native syntax (`?.`, `??`, `structuredClone()`) over utility-library helpers.
- Prefer the generic array types (`Array<T>`, `ReadonlyArray<T>`) over `T[]`, so that union types read without precedence mistakes.
- Prefer named exports over default exports.

## Restrictions and Prohibitions
- Do not use `any`; use a precise type, a generic or `unknown` with narrowing.
- Do not cast with `as` or the non-null `!`; type the value strictly or narrow it with a type guard.
- Do not declare types with `interface`; use `type`.
- Do not repeat types in JSDoc (`@param {string}`), because TypeScript already declares them.
- Do not write class components; use function components.
- Do not define functions with the `function` keyword; use an arrow function assigned to a `const`.
- Do not use several boolean props for visual variants; use one `variant` prop.
- Do not use array indexes or random values as list keys; use a stable id from the data.
- Do not use `useEffect` for derived state or data computable during render; compute it during render.
- Do not write effects that depend on the run order of other effects; merge them into one effect or one custom hook.
- Do not import whole modules (`import * as`); import only the members you use.
- Do not mix `null` and `undefined` for the same meaning within one API.
- Do not disable type or lint checks inline (`@ts-ignore`, `eslint-disable`); fix the cause.

## Exceptions
- Hook that takes a derived value as argument: it is called right after that value.
- `as const`: may be used, because it narrows a literal instead of casting it.
- Test files that pass invalid input on purpose: `@ts-expect-error` with a reason applies.
- React components: a PascalCase noun applies instead of verb + subject.
- List, item, component part and list state components: two words apply instead of one.
- Library type augmentation that needs declaration merging: `interface` may be used.
- Framework contracts that require a default export (pages, config files, stories): a default export applies.
- Generator functions and function overloads: the `function` keyword applies, because arrow functions cannot express them.
- Methods of an object literal: the method shorthand applies instead of an arrow function assigned to a `const`.
