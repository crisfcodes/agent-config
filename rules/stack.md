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
- Applies to every frontend and backend project.
- Excludes how code is written: see `coding.md`.

## Mandatory Rules

### Shared
- Ensure the installed version is confirmed in the build manifest (`package.json`, `pom.xml`, `build.gradle`) before using an API.

### Frontend
- Ensure frontend code uses React with TypeScript.

### Backend
- Ensure backend code uses Java.

## Restrictions and Prohibitions

### Shared
- Do not use deprecated patterns; use the current API for the installed version.
