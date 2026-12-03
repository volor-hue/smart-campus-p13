# Issue #2 — Add a regression test for a 121-minute request

**Title:** Add a regression test for a 121-minute request
**Labels:** `test`, `regression`
**Owner (assignee):** Lashbayev Nurbek (24B031863), @volor-hue
**Status:** Open → In progress (same branch `fix/duration-feedback`, separate commit)
**Related:** depends on #1 (the new message). Closed by the same PR.

## Problem
There is no focused regression test that protects the duration boundary and the new #1 message.
A future edit could change the 120-minute limit or the wording without any test failing at the boundary.

## Current behaviour
Existing tests check 0 and 121 only inside larger suites (contract T4/T5, common suite, UI T5); none
checks 0/120/121 together with the unchanged booking decisions, and none pins the #1 wording in the UI.

## Expected behaviour
A dedicated regression test file that fails if the boundary, the message or a booking decision changes.

## Acceptance criteria
- [ ] AC-2.1 Duration 0 → `invalid_duration`, "Duration must be greater than 0 minutes."
- [ ] AC-2.2 Duration 120 → available 11:30–13:30 (upper boundary still allowed).
- [ ] AC-2.3 Duration 121 → `duration_too_long` with the exact #1 message (logic and UI).
- [ ] AC-2.4 Retest: overlap 10:30 for 60 → `overlap`; blocked room → `blocked`; adjacent 11:00 for 60 → available.
- [ ] AC-2.5 Existing bookings remain `[{start:600,end:660}]` after all checks (frozen array, same object).
- [ ] AC-2.6 The new tests fail on the baseline source for the old message only (R3/U1) and pass on the branch.
- [ ] AC-2.7 Test-only commit: no source file changes.
- [ ] AC-2.8 `npm test` command and full output are saved as evidence.
