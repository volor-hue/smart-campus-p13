# Issue #1 — Improve feedback for invalid duration > 120 minutes

**Title:** Improve feedback for invalid duration > 120 minutes
**Labels:** `bug`, `ux`, `validation`
**Owner (assignee):** Lashbayev Nurbek (24B031863), author of the fix
**Status:** Open → In progress (branch `fix/duration-feedback`)
**Related:** #2 (regression test for 121 minutes). Fixed by the PR from `fix/duration-feedback` into `main`.

## Problem
When a student asks for more than 120 minutes (for example 121), the checker correctly rejects the
request with reason code `duration_too_long`, but the message is terse and does not say what to do:

> Duration must be at most 120 minutes (requested 121).

"(requested 121)" reads like a log line. It does not say clearly that the value the user typed is the
problem or how to fix it (AC6: invalid inputs show understandable feedback).

## Steps to reproduce
1. `npm ci && npm run dev` on `main` (baseline commit 8b506c9).
2. Start time `11:30`, Duration `121`, Reference current time `09:00`, room not blocked.
3. Click **Check Availability**.

## Current behaviour
Validation Error, `reason code: duration_too_long`,
message `Duration must be at most 120 minutes (requested 121).`
(screenshot `screens/before_121_desktop.png`, `screens/before_121_mobile.png`).

## Expected behaviour
Validation Error, `reason code: duration_too_long`, with a specific, actionable message:

> Duration must be at most 120 minutes; you entered 121. Please choose 120 minutes or less.

## Acceptance criteria
- [ ] AC-1.1 Duration 121 shows `Duration must be at most 120 minutes; you entered 121. Please choose 120 minutes or less.`
- [ ] AC-1.2 The message echoes the entered value (any duration > 120 gives `you entered N`).
- [ ] AC-1.3 Reason code stays `duration_too_long`; the 1–120 limit is unchanged (120 is still available, 0 is still `invalid_duration`).
- [ ] AC-1.4 Booking decisions (overlap, blocked, adjacent 11:00) and the fictional booking data are unchanged (AC3–AC5).
- [ ] AC-1.5 All existing tests pass; regression tests from #2 pass.

## Scope
Only the duration-too-long message text in `src/utils/validation.ts` and the existing assertions that pin that text.
Out of scope: other messages, UI layout, the low-code (Node-RED) version.
