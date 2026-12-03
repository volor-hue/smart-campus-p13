# Short reflection: what collaboration prevented or improved

- **Issues before code kept the change small.** Writing #1 and #2 first fixed the scope: one message, no logic.
  The diff is 3 one-line edits plus 2 test files, and booking logic and data were not touched.
- **The tests caught a hidden dependency.** The old wording was pinned in two existing assertions
  (contract T5 and the shared common suite). Changing only `validation.ts` would have broken them. The test run
  made this visible, and the PR explains why those two expected strings changed.
- **Regression tests proved they matter.** Run against the baseline source, the new tests failed exactly where
  the behaviour was meant to change (R3, R8, U1, U4 — old message only) and passed everywhere else. Seven deliberate mutations were all caught.
- **The AI review needed verification.** Of 13 AI findings, 5 were unsupported (for example the XSS worry and the claim
  that the edited assertions weakened the suite), 1 could not be verified, and 7 were confirmed by commands. Without that check we
  would have spent time on non-problems and missed the real cross-track issue (the low-code message, TEST-5).
- **The review gate protects main.** Nothing reaches `main` without a human reviewer who is not the author.
  The agent-task spec keeps the same rule for background agents: branch, diff, logs and PR only, with no merge and no deploy.
- **The human review improved the regression coverage and kept the PR focused.** @Bekzat707 approved PR #3 on 2026-12-03 and asked two things: whether a blocked room plus 121 minutes should be tested (now pinned by R8 and U4 in 8956e1b, which confirm that validation runs before the blocked-room check), and whether very large values such as 1e21 should be formatted more clearly (pre-existing on main; tracked in follow-up issue #4 so this PR stays focused). He then re-approved the final head 8956e1b, and PR #3 was merged with a merge commit (c5bc29b) on 2026-12-03.
