---
paths:
  - "**/*.java"
---
# Coding: Backend

## Purpose
This file defines how Java code is written, so that backend code is safe, consistent and easy to read.

## Scope
- Applies to backend source code (Java), regardless of framework.
- Excludes rules shared with the frontend: see `coding.md`.
- Excludes layer rules and API boundaries: see `architecture.md`.

## Mandatory Rules
- Ensure null values are handled with `Optional` or explicit checks before use.

## Recommended Rules
- Prefer `record` for DTOs and value objects when the Java version supports it.

## Restrictions and Prohibitions
- Do not return `null` from methods; return `Optional` or an empty collection.
