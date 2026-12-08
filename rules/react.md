---
paths:
  - "**/*.{tsx,jsx}"
  - "**/use[A-Z]*.{ts,js}"
---
# React

## Purpose
This file defines how React components and hooks are written, structured and layered, so that frontend UI code is predictable, composable and easy to test.

## Scope
- Applies to React components and hooks, regardless of framework or state library.
- Excludes language rules (types, null handling, imports): see `typescript.md`.
- Excludes rules shared with every language: see `coding.md`.
- Excludes layer rules that are not specific to React: see `architecture.md`.

## Mandatory Rules

### Components
- Ensure frontend UI code uses React.
- Ensure components are small, reusable function components.
- Ensure components are presentational, receiving data and callbacks through props or hooks.
- Ensure larger components are built by composing smaller ones that each do one thing, so that they are easy to test and maintain.
- Ensure component names are simple nouns that state what the component shows.
- Ensure list components end in `List` and their item components in `Item`, sharing the same subject (`UserList`, `UserItem`).
- Ensure a list and its item are separate components, so that the list only iterates and the item only renders one element.
- Ensure the parts of a component start with the parent's name (`CardHeader`, `CardFooter`).
- Ensure the empty, loading and error states of a list are separate components named subject + `Empty`, `Skeleton` or `Error` (`UserEmpty`, `UserSkeleton`, `UserError`).
- Ensure each component has its own file, named after the component (`Card.tsx`).
- Ensure component props are wrapped in `Readonly` (`type SomeComponentProps = Readonly<ComponentProps>`).
- Ensure component props types are named `{Component}Props` (`CardProps`).
- Ensure a component body follows this order: hook calls, derived values (including `useMemo`), event handlers (including `useCallback`), effects, render (`return`).
- Ensure conditional rendering uses a ternary with an explicit `null` (`condition ? <Card /> : null`), never `condition && <Card />`, so that the empty case is explicit.
- Ensure components and callbacks are assigned to a named constant, so they appear by name in stack traces and DevTools.
- Ensure event props are named `on` + verb (`onSelect`).
- Ensure event handler callbacks are named `handle` + verb + subject (`handleOpenSettings`, `handleSubmitForm`), so that handlers are distinct from plain action functions.
- Ensure list items use stable, unique keys from the data.

### Hooks and State
- Ensure business logic lives in hooks or services.
- Ensure component logic lives in a hook named `use{Subject}` (`useUsers`), separate from what the component renders.
- Ensure custom hooks stay in the hook calls block even when they run effects internally, so that the effects block holds only direct `useEffect` and `useLayoutEffect` calls.
- Ensure the variable that receives a hook's result carries the hook's name without the `use` prefix (`useBounds()` → `bounds`, `useCartTotal()` → `cartTotal`), so that the variable states what the hook returns.
- Ensure state is lifted to the closest common parent when several components need it.

## Recommended Rules
- Prefer flat state over deeply nested state, so that updates stay simple and immutable.
- Prefer one-word component names (`Card`, `Avatar`) over longer ones, so that they are easy to read.
- Prefer simple conditional rendering (ternary with `null`, early return, extracted component) over complex logic inside JSX.
- Prefer `children` over many configuration props, so that components are composed.
- Prefer the default folders (`components/` presentation, `hooks/` reusable logic, `services/` data access, `types/` types, `constants/` shared values) when the repository has no structure of its own.

## Restrictions and Prohibitions
- Do not write class components; use function components.
- Do not use several boolean props for visual variants; use one `variant` prop.
- Do not use array indexes or random values as list keys; use a stable id from the data.
- Do not use `useEffect` for derived state or data computable during render; compute it during render.
- Do not write effects that depend on the run order of other effects; merge them into one effect or one custom hook.
- Do not put data fetching or business rules in presentational components; move them to a hook or service.

## Exceptions
- Hook that takes a derived value as argument: it is called right after that value.
- React components: a PascalCase noun applies instead of verb + subject.
- List, item, component part and list state components: two words apply instead of one.
