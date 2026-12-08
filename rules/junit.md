---
paths:
  - "**/*Test.java"
  - "**/src/test/**/*.java"
---
# JUnit

## Purpose
This file defines how backend tests are named, organized and asserted, so that a failure explains itself.

## Scope
- Applies to backend tests (JUnit 5 + Mockito + AssertJ).
- Excludes principles, anatomy and test data: see `testing.md`.
- Excludes frontend tests: see `vitest.md`.

## Mandatory Rules
- Ensure each class under test has one test class named `{ClassName}Test`.
- Ensure test methods follow `when{Scenario}_then{ExpectedResult}` in camelCase.
- Ensure assertions use AssertJ (`assertThat`).

## Recommended Rules
- Prefer Mockito unit tests over integration tests for services.

## Restrictions and Prohibitions
- Do not use `@Nested` test classes; keep one flat test class.

## Examples
- Valid: a test with the naming convention and a blank line between arrange and act/assert.
```java
@Test
void whenUserDoesNotExist_thenThrowsNotFoundException() {
    when(userRepository.findById(1L)).thenReturn(Optional.empty());

    assertThatThrownBy(() -> userService.getUser(1L))
        .isInstanceOf(NotFoundException.class);
}
```
