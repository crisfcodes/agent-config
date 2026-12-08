---
paths:
  - "**/*.{test,spec}.{ts,tsx,js,jsx}"
  - "**/*Test.java"
  - "**/src/test/**/*.java"
  - "**/{vitest,jest}.config.*"
---
# Testing

## Purpose
This file defines the principles, anatomy and data of tests in any stack, so that tests are trustworthy and read the same in every project.

## Scope
- Applies to frontend and backend tests.
- Excludes frontend test tools and naming: see `vitest.md`.
- Excludes backend test tools and naming: see `junit.md`.
- Excludes production code rules: see `coding.md`.

## Mandatory Rules

### Principles
- Ensure new behavior and fixed bugs are covered by a test written and seen failing before the implementation (Test-Driven Development, TDD), so that tests are timely.
- Ensure unit tests are fast, using fake timers or controlled responses instead of real waits.
- Ensure unit tests are isolated, with no dependence on other tests, execution order, shared mutable state or external systems (network, real databases, file system).
- Ensure unit tests are repeatable, controlling time, randomness, locale, environment values, paths and operating system differences.
- Ensure unit tests are self-validating, with explicit assertions that need no manual check of logs or output.

### Anatomy
- Ensure each test name states the unit under test, the scenario and the expected result, so that a failure is clear to people who do not know the code.
- Ensure each test covers one behavior.
- Ensure each test follows Arrange, Act, Assert (AAA): set up the data or environment, run the unit once, then verify the result.
- Ensure arrange, act and assert are separated by a blank line.
- Ensure assertions are declarative matchers that read like the requirement.
- Ensure expected values are written inside the assertion (`expect(result).toBe(89.99)`), so that the reader does not scroll to find them.
- Ensure tests verify the public behavior of the unit.
- Ensure the same logic with several roles, states or inputs uses one parameterized test (`test.each`, `@ParameterizedTest`).
- Ensure tests of failures use the dedicated error assertion (`toThrow`, `rejects`, `assertThatThrownBy`) and check the error type or code.

### Data
- Ensure input data resembles production data in form and variety, using generated values with no real personal data.
- Ensure a test shows in its body every value that causes its result, so that no hidden fixture explains the outcome.
- Ensure random data generators use a fixed seed.
- Ensure test data comes from a builder named `createTest{Entity}` that returns a new object with valid defaults and accepts overrides (`createTestUser({ role: 'admin' })`), so that each test shows only the values that matter.

## Recommended Rules
- Prefer stubs and spies over mocks that assert internal calls.
- Prefer a test double only when it checks behavior that appears or could appear in the requirements.
- Prefer property-based testing (`fast-check`, `jqwik`) when a unit accepts many input combinations and the project already has the library.
- Prefer tags (`#sanity`, `#cold`, JUnit `@Tag`) when a suite needs subsets for different moments (save, commit, pull request).
- Prefer the red, green, refactor cycle, starting with the simplest code that passes the test.
- Prefer short, simple tests over long multi-step ones.
- Prefer fast unit tests over end-to-end tests for logic, so that end-to-end tests stay focused on user journeys.
- Prefer happy-path user journeys as the default end-to-end coverage.
- Prefer a small helper or fixture over repeated setup.

## Restrictions and Prohibitions
- Do not write comments in tests; let names and code explain the test.
- Do not write conditional logic or loops inside a test; use a matcher or a parameterized test.
- Do not test private members or internal state; assert the public result.
- Do not mock functions internal to the unit under test; assert the output of its public function, because those mocks couple tests to the implementation and block refactoring.
- Do not assign to global objects (`window.alert = vi.fn()`); use a spy and restore it after each test, because the change leaks into other tests.
- Do not use `try`/`catch` to assert an error; use the dedicated error assertion.
- Do not use placeholder data (`foo`, `bar`, `test123`); use realistic values.
- Do not write tests for what the type system already guarantees.
- Do not add test-only branches to production code (routes, query parameters, environment values); keep that setup in the test harness (helpers, fixtures, seed helpers).
- Do not share one data object across tests; call its builder in each test, because a change in one test leaks into the others.
- Do not keep mutable state in suite-level variables; create it inside each test, so that tests run in any order and a failure is easy to debug.
- Do not write several near-identical tests; use a parameterized test.
- Do not use long or external snapshots; use inline snapshots of 3 to 7 lines.

## Exceptions
- Snapshots of a schema or of a document that rarely changes: long or external snapshots apply.
- Expected values in assertions: literals apply instead of the named constants that `coding.md` requires.
- Parameterized tests: the expected value comes from the case table.
- Mock functions: a suite-level declaration applies, when `beforeEach` clears it and sets its values.
- Edge cases that cannot be reproduced credibly at a lower level (accessibility audits in a real browser): end-to-end coverage applies.
