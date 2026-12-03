# Simulated AI-agent review of the PR diff (read-only)

**Reviewer:** Grok Bot v4.7 (AI assistant), simulated multi-agent review with three roles: Security, Performance, Tests.
**Mode:** read-only. The reviewer read `git diff main..fix/duration-feedback` (`evidence/pr_diff.patch`) and the linked
acceptance criteria (#1, #2, AC1–AC6). It changed no repository file. Every probe, benchmark and mutation ran in a
throwaway git worktree under /tmp that was deleted afterwards. `git status` in the repo stayed clean.
**Diff reviewed:** main 8b506c9 → fix/duration-feedback bfa0f05 (commits 32a0205, bfa0f05), 5 files, +143/−3.
**Date:** Thu 3 Dec 2026, 15:05–15:08 (Asia/Almaty, UTC+5).

**Prompt used:**
> Review this PR diff in read-only mode. Do not edit files. Take three roles: (1) security reviewer:
> permissions, secrets and input risks; (2) performance reviewer: unnecessary work and regressions;
> (3) test reviewer: missing cases and weak assertions. For every finding give file:line, severity
> (High/Medium/Low/Info) and a command or test that would confirm or refute it. Do not claim anything you cannot point to.

**Rule applied:** no AI claim is accepted without independent verification. Each finding below was checked against
the code or by running a command, and classified **Confirmed** (evidence supports it), **Unverified** (could not be
checked here) or **Unsupported** (evidence contradicts it).

## Findings

| ID | Role | File:line | Claim | Severity | Verification (command / evidence) | Result |
|---|---|---|---|---|---|---|
| SEC-1 | Security | src/utils/validation.ts:109, src/App.tsx:256 | The entered value is echoed into the message and could allow HTML/script injection (XSS). | Info | Only `/^-?\d+$/` input reaches the template (validation.ts:93, :96, :99). React renders `{result.message}` as text (App.tsx:256, :294). There is no `innerHTML`/`dangerouslySetInnerHTML` in src (grep). Probe `"121<script>"` gives `invalid_duration` (evidence/ai_review_probes.json). | **Unsupported** |
| SEC-2 | Security | evidence/pr_diff.patch (all added lines) | The diff adds no secrets, credentials, network calls, new dependencies or permissions. | Info | `git diff main..fix/duration-feedback \| grep -iE '^\+.*(key\|secret\|token\|password\|http)'` gives no match. package.json and package-lock.json are not in the diff. | **Confirmed** |
| SEC-3 | Security / UX | src/utils/validation.ts:96, :109 | A huge digit string is echoed in scientific notation. | Low | Probe `"1000000000000000000000"` gives "…you entered 1e+21…". This is pre-existing: main gives "(requested 1e+21)" (evidence/ai_review_probes_on_main.json). It is not exploitable; it only makes the wording less clear for absurd input. | **Confirmed** (pre-existing, non-blocking; human reviewer decides) |
| PERF-1 | Performance | src/utils/validation.ts:109 | The change adds no runtime cost; only the template text changed. | Info | Micro-benchmark, 200k checks of a 121-min request, median of 5: main 0.240 µs/call, branch 0.233 µs/call (noise). Bundle 155.87 → 155.91 kB (evidence/perf_bench.txt, *_checks.txt). | **Confirmed** |
| PERF-2 | Performance | src/App.duration.test.tsx:18–39 | The new UI test renders App 3 times and noticeably slows the suite. | Low | The file runs in about 134 ms. The whole-suite wall time was 926 ms on main and 1.10 s on the branch, which includes 11 new tests and run-to-run variance. No meaningful regression. | **Unsupported** |
| TEST-1 | Tests | src/utils/contract.test.ts:57, src/utils/common_cases.json:9 | The existing assertions were edited, which may weaken the suite (AGENTS.md forbids editing tests only to make them pass). | Medium | The matchers stay exact (`toBe` / `toEqual`). Only the expected string changed, to the wording that #1 requires. Mutation M3 (old message restored) makes the tests fail (evidence/mutation_check.txt). | **Unsupported** (the edit is a requirement change, not a weakening) |
| TEST-2 | Tests | src/utils/duration.regression.test.ts:21–100 | The new tests would not catch a boundary or decision regression. | Medium | 7 mutants, all killed: M1 `>121` (R3, U1), M2 `>=120` (R2, U2), M3 old text (R3, U1), M4 zero allowed (R1), M5 touching = overlap (R6), M6 blocked disabled (R5), M7 bookings mutated (R2, R4, R6, R7, U3). | **Unsupported** |
| TEST-3 | Tests | src/utils/duration.regression.test.ts (no such case) | No test covers precedence when the room is blocked and the duration is 121. | Low | grep shows no existing test that combines blocked=true with 121. Probe: blocked + 121 gives `duration_too_long`, which matches the documented order validation → blocked → overlap (availability.ts header comment). | **Confirmed** (gap; candidate follow-up test) |
| TEST-4 | Tests / maintainability | validation.ts:109, contract.test.ts:57, common_cases.json:9, duration.regression.test.ts:9–10, App.duration.test.tsx:24–26 | The new message string is duplicated in 5 places, so a future wording change needs 5 edits. | Low | grep "you entered" finds 5 locations. This is intentional: the tests pin the exact user-facing text. A shared constant would reduce duplication but would also weaken the "exact text" check. | **Confirmed** (accepted trade-off) |
| TEST-5 | Tests / consistency | src/utils/common_cases.json:9 | common_cases.json was shared with the low-code HTTP runner. The Node-RED flow still emits the old message, so the two tracks now differ. | Medium | grep of /workspace/a6/low-code/data/flows.json shows "Duration must be at most 120 minutes (requested ' + duration + ').'". The low-code track is not in this repository. | **Confirmed** (out of scope; follow-up issue) |
| TEST-6 | Tests | src/App.duration.test.tsx:36–39 | U3 is a weak assertion because App never writes the fixture. | Low | Mutation M7 (the checker pushes into the bookings array) makes U3 fail, so U3 does detect fixture mutation. | **Unsupported** |
| A11Y-1 | Tests / UX | src/App.tsx:245 | Screen readers may not announce the longer message. | Low | The panel has `role="alert"`, which should announce it. No screen reader is available in this environment to check real behaviour. | **Unverified** |
| UX-1 | Tests / UX | screens/after_121_mobile.png | On a 390 px screen the new message wraps to 3 lines but stays fully visible. | Info | Screenshot inspected: the whole text is visible inside the alert. | **Confirmed** |

## Summary
- Confirmed: SEC-2, SEC-3 (pre-existing, Low), PERF-1, TEST-3 (gap, Low), TEST-4 (trade-off, Low), TEST-5 (Medium, outside this repo), UX-1.
- Unsupported: SEC-1, PERF-2, TEST-1, TEST-2, TEST-6.
- Unverified: A11Y-1.
- No High findings. No blocking finding for this PR.
- Suggested follow-ups for the human reviewer to accept or reject: add a "blocked + 121" precedence test (TEST-3),
  open an issue for the low-code message (TEST-5), and decide whether absurd values need special wording (SEC-3).

The AI review is advisory only. It does not replace the human review and does not count as approval.
