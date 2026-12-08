---
paths:
  - "**/*.{ts,tsx,js,jsx,mjs}"
  - "**/*.astro"
  - "**/*.java"
  - "**/package.json"
  - "**/pom.xml"
  - "**/build.gradle*"
---
# Stack

## Purpose
This file defines the approved technologies and how to confirm their versions, so that code uses only current APIs of the installed stack.

## Scope
- Applies to every project, regardless of technology.
- Excludes how code is written: see `coding.md`.
- Excludes the language and framework of each technology: see `typescript.md`, `react.md` and `java.md`.

## Mandatory Rules
- Ensure the installed version is confirmed in the build manifest (`package.json`, `pom.xml`, `build.gradle`) before using an API.

## Restrictions and Prohibitions
- Do not use deprecated patterns; use the current API for the installed version.
