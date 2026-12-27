# Any one stamp can differ, but a single history has few differences

For the [two-goal frost example](QuietSpacing.md) consider a prefix of 17,520 half-hour readings. Every reading could show the original difference if we choose the weather sequence for that reading. Along **any single endpoint sequence**, at most 41 readings can differ. This is an upper bound in an exact synthetic cell. We have no evidence that 41 is achievable.

## A bound that grows logarithmically

Let n and m be split stamps with m > n. The [odd displacement argument](QuietSpacing.md) with lag m − n gives

    (3/4)ⁿ > 1/(2 · 3^(m−n)), or equivalently 2 · 3ᵐ > 4ⁿ.

Write r = log(4)/log(3) and c = log(2)/log(4/3). The inequality says m − c > r(n − c). From the first split at or after stamp 3, the positive distance from c grows by a factor greater than r at each successive split. There are therefore at most O(log N) split readings in N observations.

To compute an integer upper bound, relax all weather constraints except that inequality. Start at zero and repeatedly take the earliest permitted later stamp. The earliest successor is nondecreasing in the starting stamp, so by induction each greedy choice is no later than the corresponding stamp of any feasible list. Satisfying consecutive constraints suffices for every earlier stamp since 4ⁿ increases. This proves optimality for the relaxation alone.

## The relaxation loses information

The first two rows show the true and relaxed maxima for prefix lengths 1 through 18, including stamp zero. Each subsequent row gives length, upper bound and the rounded ratio of the two.

```
true 1 2 3 4 5 6 7 8 8 9 9 9 9 9 10 10 10 10
relaxed 1 2 3 4 5 6 7 8 8 9 9 10 10 10 11 11 11 11
18 11 0.61111111
48 16 0.33333333
336 24 0.07142857
17520 41 0.00234018
```

The first overestimate occurs at length 12. For the fixed neural material each difference adds the same signed parameter contrast, so the ratio bounds the size of the mean contrast relative to the continuous midpoint control. That control splits at every stamp. The endpoint bound falls below 0.235% over 365 days of half-hour readings. This is a deliberately constant, fully frozen setting with no thaw, new action, camera filtering or state rounding. The year measures the length of the thought experiment only. Rounding the [stored state](QuietStorage.md) can invalidate the bound.

Run `python -B inheritance/test_quiet_density.py`. The [planned checks](QuietDensityPlan.md) compare every prefix through 336 with an independent longest-path calculation and check integer inequalities for every chosen stamp and its predecessor through the longest prefix. Exhaustive word checks cover only the first 18 readings.
