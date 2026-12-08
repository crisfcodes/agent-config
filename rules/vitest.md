---
paths:
  - "**/*.{ts,tsx,js,jsx}"
  - "**/{vitest,jest}.config.*"
---
# Testing: Frontend

## Purpose
This file defines how frontend unit tests are named, organized and mocked, so that their data flow is easy to follow.

## Scope
- Applies to frontend unit tests (Vitest/Jest + Testing Library).
- Excludes principles, anatomy and test data: see `testing.md`.
- Excludes backend tests: see `testing-backend.md`.

## Mandatory Rules
- Ensure test files are named `.test.ts` or `.test.tsx`.
- Ensure tests are grouped in two `describe` levels (unit under test, then its method or behavior), with `test()` blocks inside the second level, so that a report shows what failed.
- Ensure test names follow `When {scenario}, then {expected result}`.
- Ensure types are imported from source or a shared test-utils/fixtures file.
- Ensure elements are queried by role, label or text (`getByRole`, `getByLabelText`, `getByText`), so that tests also check accessibility.
- Ensure module mocks declare `vi.fn()` inside `vi.mock`, are imported by the test and get their values through `vi.mocked(...)` in `beforeEach` or the test.
- Ensure global methods are replaced with `vi.spyOn` and restored with `vi.restoreAllMocks()` in `afterEach`, so that a failing test also restores them.
- Ensure async tests use `async`/`await` and await every promise and async assertion, so that an unhandled promise cannot create a false positive.
- Ensure async failures are asserted with `await expect(promise).rejects.toThrow('{message}')`.
- Ensure async results are asserted by their value or shape (`toEqual`, `toMatchObject`).
- Ensure timeouts are tested with fake timers.

## Recommended Rules
- Prefer assertions on behavior the user sees over implementation details (CSS classes, exact request headers, incidental markup) when those details are not the contract under test.

## Restrictions and Prohibitions
- Do not use `.spec` files; use `.test`.
- Do not use `it()`; use `test()`.
- Do not nest more than two `describe` levels, because each extra level makes a test harder to understand.
- Do not define types (`type`, `interface`, `enum`) in test files; import them.
- Do not use `getByTestId` when an accessible query can find the element; fix the markup or query by role, label or text.
- Do not use `vi.hoisted`; declare the mock with `vi.fn()` inside `vi.mock`, because hoisted state hides how data flows through the test.
- Do not use `.then()` or `.catch()` in tests; use `await` and `rejects`.
- Do not assert an async result with only `toBeDefined`; assert its value or shape.

## Examples
- Valid: the unit, its method, then the scenario and result in the test name.
```ts
describe('ProductService', () => {
  describe('add', () => {
    test('When no price is specified, then the product status is pending approval', () => {
      const product = { name: 'Notebook', price: undefined };

      const result = new ProductService().add(product);

      expect(result.status).toBe('pendingApproval');
    });
  });
});
```
- Invalid: a third `describe` level, `it()` and a name without scenario or result, because a failure says nothing.
```ts
describe('ProductService', () => {
  describe('add', () => {
    describe('price', () => {
      it('adds product', () => {});
    });
  });
});
```
- Valid: several roles of one behavior in a single `test.each`.
```ts
describe('AccountApi', () => {
  describe('getAccount', () => {
    test.each([
      { role: 'admin', status: 200 },
      { role: 'viewer', status: 403 },
      { role: 'unauthenticated', status: 401 },
    ])('When the role is $role, then the status is $status', ({ role, status }) => {
      const response = callApiAs(role);

      expect(response.status).toBe(status);
    });
  });
});
```

## Exceptions
- Browser APIs that jsdom does not implement: a polyfill in the global test setup applies, because `vi.spyOn` needs an existing method.
