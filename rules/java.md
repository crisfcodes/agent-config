---
paths:
  - "**/*.java"
---
# Java

## Purpose
This file defines how Java backend code is written and layered, so that backend code is safe, consistent and easy to read.

## Scope
- Applies to backend source code (Java), regardless of framework.
- Excludes rules shared with every language: see `coding.md`.
- Excludes layer rules that are not specific to Java: see `architecture.md`.
- Excludes backend tests: see `junit.md`.

## Mandatory Rules
- Ensure backend code uses Java.
- Ensure null values are handled with `Optional` or explicit checks before use.
- Ensure code follows the project's layering (controller → service → repository).
- Ensure API boundaries use DTOs.

## Recommended Rules
- Prefer `record` for DTOs and value objects when the Java version supports it.

## Restrictions and Prohibitions
- Do not return `null` from methods; return `Optional` or an empty collection.
- Do not put business logic in controllers; move it to a service.
- Do not expose JPA entities in the API; map them to DTOs.
