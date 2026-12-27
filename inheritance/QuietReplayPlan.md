# Hold the forcing fixed across storage rules

Select the printed p = 12 prefix and period from [the storage search](QuietStorage.md). The sequence was chosen because it yields recurring fixed-point splits. Report the exact number of splits, last split and first difference from exact split status over stamps 0 through 17,519, using the same shared forcing for both cells and every arithmetic rule.

Compare exact rational states, 12-bit fractional fixed-point ties-to-even, native binary64 on the normalized offset x in [0,1] with x ← x + (goal − x)/4, and the same binary64 operation on code 108+x with goal 108 or 109. Use output threshold 0.5 or 108.5 inclusive, as applicable. These are deliberately specified arithmetic controls. No game claim or inference to other sequences.

Check exact via independent uncentered and centered integer recurrences. Recheck fixed point via integer transition versus rational rounding, replay all fixed periods and verify the 1,167 lower bound. Check both floating recurrences by independently rounding the exact intermediate values and check statuses on every stamp. Keep negative or matching outcomes. Limit conclusions to this adversarial witness.
