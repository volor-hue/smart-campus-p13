# PR: Clearer feedback for duration over 120 minutes + regression tests

**Branch:** `fix/duration-feedback` → `main`
**Author:** Lashbayev Nurbek (24B031863)
**Reviewer:** Saparbek Bekzat (23B030393, @Bekzat707). Approved on 2026-12-03 (commit bfa0f05). A test-only follow-up commit was added afterwards; he approved the final head 8956e1b on 2026-12-03 (16:50 and again 16:51 Asia/Almaty). The author did not self-approve. Merged as c5bc29b.

Closes #1
Closes #2

## Problem
For a 121-minute request the app answered `Duration must be at most 120 minutes (requested 121).`
The rejection was correct, but the message did not clearly say that the entered value is the problem
or what to do (AC6). There was also no focused regression test around the 120-minute boundary.

## Change
New message for any duration > 120 (reason code unchanged, `duration_too_long`):

> Duration must be at most 120 minutes; you entered 121. Please choose 120 minutes or less.

Booking logic, the 1–120 limit, validation order and the fictional booking data are unchanged.

## Commits
| Commit | Message | Issue |
|---|---|---|
| `32a0205` | fix: clearer feedback for duration over 120 minutes (#1) | #1 |
| `bfa0f05` | test: regression for 121-minute duration (#2) | #2 |
| `8956e1b` | test: pin validation order for blocked room + 121 minutes (#2) | #2 (addresses review comment by @Bekzat707) |

## Changed files (`git diff --stat main..fix/duration-feedback`)
| File | Change | Why |
|---|---|---|
| `src/utils/validation.ts` | 1 line | new message text (line 109) |
| `src/utils/contract.test.ts` | 1 line | existing T5 assertion updated to the new required text (same exact `toBe`) |
| `src/utils/common_cases.json` | 1 line | shared T5 expected message updated to the new text |
| `src/utils/duration.regression.test.ts` | new, 111 lines | R1–R8: 0 / 120 / 121, overlap, blocked, adjacent, bookings unchanged, blocked+121 order |
| `src/App.duration.test.tsx` | new, 54 lines | U1–U4: UI message for 121, 120 still available, fixture unchanged, blocked+121 order |

5 files changed, 168 insertions(+), 3 deletions(−).

## Test evidence
- Baseline `main` 8b506c9: `npx vitest run` → **81/81 passed** (`evidence/baseline_main_vitest.txt`).
- Branch 8956e1b (after review follow-up): `npx vitest run` → **94/94 passed** (81 existing + 13 new) (`evidence/branch_vitest_after_review.txt`, `evidence/merge_gate_vitest.txt`).
- Merged main c5bc29b: **94/94 passed** (`evidence/merged_main_vitest.txt`).
- Earlier branch head bfa0f05 (the commit that was reviewed): **92/92 passed** (`evidence/branch_vitest.txt`).
- New tests on the baseline source: **9 passed, 4 failed (R3, R8, U1, U4)**, failing only on the old message (`evidence/regression_tests_on_baseline_after_review.txt`). Reason code and validation order match the branch; only the wording differs.
- `npm run typecheck`, `npm run lint`, `npm run build`: exit 0 (`evidence/branch_checks_after_review.txt`).
- Mutation check (on bfa0f05): 7/7 mutants killed (`evidence/mutation_check.txt`).
- Test table: `evidence/test_table.md`.

## Screenshots
- Before (main): `screens/before_121_desktop.png`, `screens/before_121_mobile.png`
- After (branch): `screens/after_121_desktop.png`, `screens/after_121_mobile.png`, plus `after_120_desktop.png`, `after_0_desktop.png`
- Live demo: https://volor-hue.github.io/smart-campus-p13/ (`screens/live_demo_121_desktop.png`, `live_demo_121_mobile.png`, `live_demo_120_desktop.png`). GitHub Pages from branch `gh-pages`, commit 7c36fcfe2001494203b270c581e2154064601837.

## Review follow-up
- @Bekzat707 approved PR #3 on 2026-12-03 (https://github.com/volor-hue/smart-campus-p13/pull/3#pullrequestreview-6168852923).
- Very large values such as `1e21` still show `you entered 1e+21`. Pre-existing on `main`. Tracked in issue #4: https://github.com/volor-hue/smart-campus-p13/issues/4
- Blocked room + 121 minutes is pinned in 8956e1b (R8, U4): validation runs before the blocked-room check, so the result is `duration_too_long`.
- Re-review of head 8956e1b requested: https://github.com/volor-hue/smart-campus-p13/pull/3#issuecomment-7377034453 ; re-approved: https://github.com/volor-hue/smart-campus-p13/pull/3#pullrequestreview-6169164703

## Risks
- Low: user-facing wording change only; anything that matched the old text breaks. In this repo only the two pinned assertions did, and both were updated.
- Low (pre-existing): an absurdly large value is echoed in scientific notation (`you entered 1e+21`). Same as on main (`requested 1e+21`). Follow-up issue #4.
- Medium, outside this repo: the low-code Node-RED version from earlier practices still shows the old message, so the two tracks now differ. Follow-up issue suggested.
- No secrets, no new dependencies, no network calls, no deployment.

## Checklist
- [x] Linked issues #1 and #2
- [x] Focused diff; booking logic and fictional data unchanged
- [x] Tests pass locally; evidence attached
- [x] Review comments answered
- [x] Human reviewer approval of the final head 8956e1b (also an earlier approval on bfa0f05)
- [x] Merged with a merge commit (c5bc29b) after tests passed
