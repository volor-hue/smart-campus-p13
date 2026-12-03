# Background-agent task spec (hypothetical) — Issue #2

**Status:** design only. No background agent was launched; no paid agent was used.

## Goal
Add regression tests for a 121-minute request (Issue #2) to the Smart Campus Room Availability Checker,
using only fictional test data, and return the work for human review.

## Inputs
- Repository: smart-campus-p13 (https://github.com/volor-hue/smart-campus-p13), base branch `main` at the baseline commit 8b506c9.
- Issue #2 text and acceptance criteria AC-2.1 … AC-2.8; project rules in `AGENTS.md`.

## Isolation and sandbox
- Runs in an isolated, ephemeral cloud sandbox (container/VM) with a fresh clone. Nothing is shared with any developer machine.
- Network: package registry only, for `npm ci` from the lockfile. No other outbound access.
- Git credentials scoped to **push to a new feature branch only** (for example `agent/issue-2-regression-121`). Branch protection on `main` stays on.
- No access to secrets, `.env*` files, production systems, databases, deployment or hosting settings.
- Runtime limit: 20 minutes wall clock, at most 3 test iterations. Stop and report when the limit is reached.

## Allowed files
- Create: `src/utils/duration.regression.test.ts`, `src/App.duration.test.tsx`.
- Read only: everything else in `src/`, `package.json`, `README.md`, `AGENTS.md`.
- Forbidden to modify: `src/utils/validation.ts`, `src/utils/availability.ts`, `src/utils/canBook.ts`, `src/data/fixtures.ts`,
  `package.json`, `package-lock.json`, configs, CI files and existing tests. If a source change looks necessary, stop and ask.

## Allowed commands
`git clone`, `git switch -c agent/issue-2-regression-121`, `git add` (allowed files only), `git commit`, `git push origin <feature branch>`,
`npm ci`, `npm test` / `npx vitest run`, `npm run typecheck`, `npm run lint`, `npm run build`, `git diff`, `git log`.

## Forbidden actions
- Reading, printing or creating secrets, API keys or tokens; adding real personal data.
- Any production access, deployment or publishing (including a "publish" button).
- Pushing to or merging into `main`; force-push; rewriting history; skipping hooks; approving its own PR.
- Adding, removing or upgrading dependencies.
- Weakening, deleting or skipping existing tests (`.skip`, `.only`, loosened matchers).
- Changing booking logic or the fictional booking data.

## Required outputs
1. Feature branch `agent/issue-2-regression-121` with one commit `test: regression for 121-minute duration (#2)`.
2. `git diff main...agent/issue-2-regression-121` (test files only).
3. Test logs: full `npx vitest run --reporter=verbose` output with exit code, plus typecheck, lint and build exit codes.
4. A draft pull request into `main` with: problem, changed files, the test table (input / expected / observed), risks, `Closes #2`, and a note that no source file was changed.
5. A short run report: commands run, duration, anything it could not do.

## Human approval gate
- The PR stays a draft until a human reviewer has read the diff and the logs.
- A human re-runs `npm ci && npm test` (or checks CI) and confirms the 0/120/121 and retest cases.
- Merge only after a human approves the PR; the agent cannot merge.

## Rollback
- Before merge: close the PR and delete the agent branch; `main` is untouched.
- After merge: `git revert <merge-commit>` on a new branch, open a revert PR, run the tests, merge after human approval.
  No deployment happens, so there is nothing to roll back in production.
- Revoke the agent's sandbox token after the task, whatever the outcome.
