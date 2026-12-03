# Human code review — PR #3

Copied from the real GitHub PR conversation. Nothing here is invented.

- **Reviewer:** 23B030393, Saparbek Bekzat (GitHub @Bekzat707)
- **PR:** #3, https://github.com/volor-hue/smart-campus-p13/pull/3
- **Reviewed commit (approval):** bfa0f05ccef144de1f550fd792f29d27578f6038
- **Review URL:** https://github.com/volor-hue/smart-campus-p13/pull/3#pullrequestreview-6168852923
- **Checked:** behaviour vs #1/#2 acceptance criteria · security · readability · regression coverage
- **Author follow-up commit:** 8956e1bb9fbc2bf204e7e3ef0657ec7e3f04844b (test-only). Re-approved by the reviewer on this head.

| # | File:line | Reviewer comment / question | Author response | Change made (commit) |
|---|---|---|---|---|
| 1 | src/utils/common_cases.json:6 | The changes look good. The validation logic is clear, and the regression tests cover the main cases. I have a couple of minor suggestions, but I found no critical issues. Approved. | Thank you for the review and the approval, @Bekzat707. I have addressed your two suggestions as follows: the validation-order case (blocked room + 121 minutes) is now pinned by tests in 8956e1b, and the very large number formatting issue is tracked in follow-up issue #4 so this PR stays focused. Details are in the replies below. | no change: summary |
| 2 | src/utils/common_cases.json:6 | The validation message is clearer now. However, very large numbers like 1e21 may still produce confusing output. Consider formatting or limiting the displayed value. | Agreed. This is pre-existing behaviour on `main`: the same input already produced `requested 1e+21` in the baseline message. I am keeping this PR focused on the 121-minute wording, and I have opened issue #4 to format or cap very large duration values in the validation message: https://github.com/volor-hue/smart-campus-p13/issues/4 | issue #4 |
| 3 | src/utils/common_cases.json:6 | Good job covering the main duration cases. It may also be useful to test a blocked room with 121 minutes to verify that the validation checks work in the correct order. | Done in 8956e1b (https://github.com/volor-hue/smart-campus-p13/commit/8956e1bb9fbc2bf204e7e3ef0657ec7e3f04844b). I checked the current code first: `checkAvailability` runs `validateRequest` (including the duration limit) before the blocked-room check, so a blocked room with duration 121 is rejected as `duration_too_long`, not `blocked`. R8 in `src/utils/duration.regression.test.ts` (and UI test U4) asserts that order without changing any source. The full suite is now 94/94, with typecheck, lint and build still exiting 0. | 8956e1bb9fbc2bf204e7e3ef0657ec7e3f04844b |

- **Decision:** Approve, twice. (1) on bfa0f05, 2026-12-03 16:32 Asia/Almaty (11:32:52Z), review 6168852923. (2) on the final head 8956e1b, 2026-12-03 16:50:07 Asia/Almaty (11:50:07Z), review 6169164703, repeated 16:51:34 (review 6169188457).
- **Justification (re-approval, his own words):** The new R8 and U4 tests correctly cover the blocked room + 121 minutes scenario and confirm the validation order. The existing booking logic remains unchanged. The changes look good. Approved.
- **Date/time:** 2026-12-03 16:32 (Asia/Almaty, UTC+5)
- **Screenshot:** screens/github_pr_merged_conversation.png
- **Merge:** PR #3 merged 2026-12-03 16:53:27 Asia/Almaty (11:53:27Z), merge commit c5bc29b3ac518868dedd12851432279008234616
- **Reply URLs:** https://github.com/volor-hue/smart-campus-p13/pull/3#discussion_r4784128582 , https://github.com/volor-hue/smart-campus-p13/pull/3#discussion_r4784129025 , https://github.com/volor-hue/smart-campus-p13/pull/3#discussion_r4784129532
- **Re-review request comment:** https://github.com/volor-hue/smart-campus-p13/pull/3#issuecomment-7377034453
