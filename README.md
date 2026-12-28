# agent-config

Global conventions for any AI agent. Agents do not read this README.

## Contents

| File | What it is |
|---|---|
| `AGENTS.md` | Rules that always apply, plus the index of `rules/`. What sits between the `team` markers is shared with projects; the rest is personal |
| `rules/<topic or technology>.md` | Rules by topic (`testing`) or by technology (`react`, `java`), in a flat folder. Claude loads them only through `paths:`; other agents read them by following the index in `AGENTS.md` |
| `templates/pull_request_template.md` | Standard PR description format for any project, based on the Kubernetes, Angular, React and Next.js templates |
| `skills/<name>/SKILL.md` | Procedures (commit, writing standard, etc.) |
| `install.sh` | Links each agent's global folder to this repo and enables automatic sync |
| `hooks/sync-config-with-github.py` | Commits and pushes each change when a Claude response ends, and pulls when a session starts. Tests: `python3 -B hooks/test_sync_config_with_github.py` |
| `hooks/block-secrets.py` | Blocks prompts, file writes and Bash commands that contain secrets, in every project. Tests: `python3 -B hooks/test_block_secrets.py` |
| `hooks/block-dangerous-commands.py` | Blocks Bash commands that could destroy work or publish by accident, and asks before risky ones, in every project. Tests: `python3 -B hooks/test_block_dangerous_commands.py` |
| `.github/workflows/pr-review.yml` | Automatic PR review, reusable from any repo |
| `.github/workflows/ci-fix.yml` | Uses Claude to fix a failing CI on a PR and pushes the fix (maximum 2 attempts), reusable from any repo |
| `.github/workflows/dependency-review.yml` | Uses Claude to decide on major Dependabot updates: merge, migration or human review, reusable from any repo |
| `.github/workflows/agent.yml` | Agent that implements issues or changes when the owner writes `@claude`, reusable from any repo |
| `scripts/sync-project.sh` and `.github/workflows/sync-project.yml` | Copy to a project the current version of the rules, skills and template it has already adopted, plus the `team` block of `AGENTS.md`, and open a PR with auto-merge |

## How it works

1. The owner edits a rule, a skill or `AGENTS.md`, by hand or by asking Claude (Claude uses the `claude-config` skill).
2. When Claude's response ends, `hooks/sync-config-with-github.py` makes one commit per changed rule or skill and pushes.
3. When a Claude session starts on any machine, `hooks/sync-config-with-github.py` pulls, so every machine uses the latest version.
4. In repos where PR review is enabled, each PR is reviewed against the `main` version of this repo.

### What is automated and what is not

| Step | Who does it |
|---|---|
| Commit, push and pull of this repo | Script `hooks/sync-config-with-github.py`, no AI. The message comes from the file name (`docs: update ui rule`) |
| Linking folders and enabling hooks | Script `install.sh`, no AI, run once per machine |
| PR review in other repos | AI (Claude, with `pr-review.yml`). Comments and fails the check if it finds bugs, security problems or convention violations that the owner has not accepted |
| Writing the PR description and fixing the PR title | AI (Claude, inside `pr-review.yml`), if the description is empty or the title does not follow Conventional Commits, following the project's `.github/pull_request_template.md` or, if none exists, `templates/pull_request_template.md` |
| Fixing a failing CI on a PR | AI (Claude, with `ci-fix.yml`). If it cannot fix it in code, it comments the cause. It does not run on Dependabot PRs, which do not receive secrets |
| Deciding major dependency updates | AI (Claude, with `dependency-review.yml`): merges if no breaking change affects the repo, migrates if the change is mechanical, otherwise labels `needs-human` and asks the owner for review |
| Implementing issues or changes requested in PRs | AI (Claude, with `agent.yml`), when the owner writes `@claude` in an issue, comment or review |
| Commits in other repos | AI (`commit` skill), only when asked and after the owner confirms |
| Editing rules and skills | The owner, or the AI when the owner asks for it |
| Adding a new rule to the `AGENTS.md` index | The owner, or the AI when the owner asks for it |
| Enabling PR review in a new repo | The owner (see below) |
| Responding to review comments | The owner |

### Validations

- This repo runs no validations: there is no lint or CI, the hook tests run by hand, and `hooks/sync-config-with-github.py` pushes any change without review.
- `install.sh` does not enable the hooks when it runs in CI (`CI` set), so that PR review does not pull or push on this repo.
- PR review fails if it finds a blocking problem; a problem the owner answered with a reason counts as accepted. The `review-override` label accepts, as an explicit owner decision, a PR that Claude cannot review because it changes the workflow that runs it; it stays in effect while the label is set.
- PR review is not repeated if the changes are identical to ones already approved (for example, after updating the branch without conflicts), uses Sonnet with a maximum of 30 turns, and does not read lockfiles or generated files, to save tokens.
- PR review blocks a PR that mixes unrelated changes (atomic PR convention); size alone does not block.
- PR review looks for bugs, violations of these conventions and of the project's, changes without tests, and accessibility, security and performance problems. It does not comment on formatting or lint.
- Each project's validations (types, lint, tests) live in that project, not here.

## Session habits

Habits for the owner, not rules for the agent:

- Keep context under about 40%: run `/compact <what to keep>` before auto-compact fires, and `/clear` when switching task.
- Start a new session for each new task; use `/handoff` to carry over only what matters.
- Rewind (`/rewind` or double Esc) to before a failed attempt and re-prompt with what was learned, instead of correcting on top of it.
- For a large feature, have the agent interview with questions, write the plan, then execute it in a fresh session.
- After a mediocre fix, ask to scrap it and implement the elegant solution with everything known now.
- Type `/go` when a change is done, so it comes back verified, reviewed and in a pull request.

## Install on a new machine

```sh
gh auth login
gh repo clone crisfcodes/agent-config ~/.agents
~/.agents/install.sh
```

Requires `jq` and being logged in to `gh` with the repo owner's account.

## Change a rule

Edit here (or from `~/.claude`, which points here); the commit and push happen automatically when Claude's response ends. PR reviews use the new version from that moment on.
When a file is added to `rules/`, it is also added to the `AGENTS.md` index.
Only technology files (`react.md`, `java.md`, `vitest.md`…) may name concrete frameworks or libraries; topic files and the `team` block may not.

## Use another agent

Add a `link_<agent>` function in `install.sh` that links its global folder to `AGENTS.md`, then run it again.

## Enable PR review in a repo

1. Install the Claude GitHub App in the repo.
2. Add the secret `CLAUDE_CODE_OAUTH_TOKEN` (`claude setup-token`).
3. Create `.github/workflows/claude-review.yml` calling `crisfcodes/agent-config/.github/workflows/pr-review.yml@main` with `secrets: inherit`.
4. To fix CI with AI, create `.github/workflows/ci-fix.yml` with `on: workflow_run` (`workflows: [CI]`, `types: [completed]`) calling `crisfcodes/agent-config/.github/workflows/ci-fix.yml@main` with `secrets: inherit`.
5. To decide major updates, call `crisfcodes/agent-config/.github/workflows/dependency-review.yml@main` with `secrets: inherit` from a workflow with `on: schedule`.
6. For the `@claude` agent, create `.github/workflows/claude.yml` calling `crisfcodes/agent-config/.github/workflows/agent.yml@main` with `secrets: inherit`, with the events `issues`, `issue_comment`, `pull_request_review_comment` and `pull_request_review`.
7. To sync the conventions, copy to the project the rules it adopts in `.agents/rules/`, the skills in `.agents/skills/`, the template to `.github/pull_request_template.md`, and the `team` block to its `AGENTS.md`. Then create `.github/workflows/sync-agent-conventions.yml` with `on: schedule` and `workflow_dispatch`, calling `crisfcodes/agent-config/.github/workflows/sync-project.yml@main` with `secrets: inherit` (requires `BRANCH_UPDATE_TOKEN`). Only what the project already has is updated; the project's own rules go outside those folders and outside the block.
