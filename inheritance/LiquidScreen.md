# A sufficient sign test removed 1,246 guard iterations

The [outward guard](LiquidGuard.md) checked 2,174 individual steps for 717 proposed liquid collapses. A preliminary comparison accepted 393 proposals immediately. The other 324 still needed 928 guard iterations. All 717 were ultimately accepted on the same synthetic training replay. Each decision concerns whether the heat stays positive within one discrete interval.

## A lower bound that costs one comparison after scaling

Write H for initial heat and n for the number of steps, including a possible shorter tail. Use the screen only for positive integer seconds with n ≤ 64, initial heat between 2⁻²⁰⁰ and 2²⁰⁰, forcing magnitude |a| ≤ 2²⁰⁰ and positive damping b ≤ 3/2. Accept nonnegative forcing. For negative forcing require

    H ≥ 2^(n + 2) |a|.

The power of two scales a binary64 value exactly in these ranges. Suppose each previous step kept at least half the starting heat of that step. Then before any remaining step the current heat h is at least H divided by 2^(n − 1) and hence at least 8|a| for cooling. Each duration d is at most 1/2 hour. The numerator h + ad is at least 15h/16 and the divisor 1 + bd is at most 7/4. The next heat is at least 15h/28, which proves the induction. Nonnegative forcing satisfies the same bound.

For separate round-to-nearest binary64 operations, d still rounds to at most 1/2. The rounded cooling pulse has magnitude at most h/16 by monotonicity, since h/16 is representable. The rounded divisor cannot exceed the representable upper bound 7/4. Rounding the addition in the numerator and then the division leaves a factor at least (15/28)(1 − 2⁻⁵³)², still above 1/2.

These last two operations stay in normal range. After at most 64 halvings the lower bound is 2⁻²⁶⁴. For an upper bound, starting from 2²⁰⁰, double the bound each step. The pulse is at most 2¹⁹⁹ in magnitude, the new bound is representable and the divisor is at least one. Even the last upper bound is only 2²⁶⁴. Tiny rounded pulses do not invalidate the monotone bounds. The claim applies to the supplied rounded coefficients and this update order.

## Checks and accounting

We kept the geometric proposal and used the outward guard whenever the preliminary screen failed. The first five rows below repeat the [work and discrepancy counts](LiquidProduct.md). Training guards reports proposals and remaining outward iterations. The last row splits fast acceptances by nonnegative and negative forcing, then gives fallback calls and their iterations.

```
collapsed 958 717 748 31
uniform 7712 11808 13824 9216
frozen 5722 11808 13824 7104
both 4265 11808 11904 5888
bytes 0 0 0 0 material 0
training guards 717 928
training 355 38 324 928
```

No [near-zero proposal](LiquidZero.md) passed the screen on the recorded platform. There were 69 fallback calls and 533 outward iterations on those probes. No false admissions, missed rime changes or [later byte differences](LiquidReturn.md) remained. All 88 strictly liquid probes still required ordinary stepping.

The [test](test_liquid_screen.py) uses exact ratios and a separate scalar calculation for every fast acceptance. It also checks neighboring threshold values, tiny inputs and the 64-step limit. Run `python -B inheritance/test_liquid_screen.py` for the [replay](liquid_screen.py). The [design](LiquidScreenPlan.md) counts solver updates, screenings and guard iterations separately. It measures no elapsed time. A phase certificate does not bound geometric endpoint error or certify the next interval. Even a [long run of matching frost codes](QuietWindow.md) can precede a later difference in the exact cell.
