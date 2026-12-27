# A repeating frost difference can be possible and still have probability zero

Under the [deliberately selected sequence](QuietReplay.md), the 12-bit grid produced 1,170 different readings in 17,520. Replace that sequence with independent fair choices of the shared goal. On every tested grid the two stored values eventually become identical with probability one. The probability of different bytes at stamp 127 on the 12-bit grid is about 2.65 × 10⁻¹⁶. Fair choices are a control. Real weather has persistence. A [follow-up](QuietMoment.md) varies how often each goal repeats.

## Match the weather before averaging

Start at opposite ends of a single code interval. A split means the lower state reads 108 while the higher reads 109. At each step both cells move one quarter of the way to a common endpoint, then round to the [storage grid](QuietStorage.md). We count the initial reading. Monotonicity preserves order, so the split probability is the upper cell's probability of reading 109 minus the lower cell's probability of reading 109. This calculation needs only two marginal distributions.

Comparing the total alone hides which readings changed. Over the first 18 readings the grids with two and three fractional bits both average just under four splits. Yet the two-bit grid adds about 0.75 splits and loses 2.97 relative to exact states on the same histories. The three-bit grid adds about 0.16 and loses 2.38. We counted losses and additions by matching every prefix of the same weather word at the same stamp.

## Why the two stored values eventually merge

Every reachable unequal pair has a path to equality on all seven grids. There is also a quantitative argument. Let u be the chance the two extreme starts remain unequal after 127 updates. A word that merges the extremes merges every possible pair by monotonicity. Independent blocks of 127 updates therefore leave probability at most uᵏ of distinct states after k blocks. Each u is strictly below one. This rules out infinitely many splits almost surely even though [cyclic exceptions exist](QuietStorage.md).

As an additional consequence, the expected number of splits after stamp 127 is at most 127u/(1 − u), below 7.1 × 10⁻¹¹ on every tested grid. This conservative bound charges all 127 subsequent readings whenever a block ends with unequal states. No analogous coalescence claim is made for exact real-valued states.

## Reproduction

The exact row gives expected splits over 18 stamps and split probability at stamp 17. Remaining rows give fractional bits, expected splits over 18, expected losses and additions over 18, split probability at 17, expected splits over 128, then split and unequal-state probabilities at 127. The last two counts are reachable unequal pairs with no path to equality and with no path to permanent byte agreement. A printed integer in the 128-reading column can reflect rounding to seven significant digits.

```
exact 407729/65536 955/65536
2 131067/32768 194737/65536 24571/32768 0.0001373291 4 7.523164e-37 1.504633e-36 0 0
3 131067/32768 311907/131072 20717/131072 0.0001373291 4 7.523164e-37 3.009266e-36 0 0
4 210949/32768 90367/131072 118705/131072 0.01959229 6.5 1.680456e-15 1.289238e-14 0 0
6 195489/32768 58989/131072 25487/131072 0.01365662 6.006957 3.721168e-16 1.192693e-14 0 0
8 817207/131072 5077/131072 3413/65536 0.01511383 6.280297 2.827694e-16 3.698355e-14 0 0
10 814051/131072 279/16384 825/131072 0.01444244 6.254264 2.617826e-16 1.375347e-13 0 0
12 407145/65536 341/32768 49/32768 0.01463318 6.256499 2.650649e-16 5.572324e-13 0 0
```

Run `python -B inheritance/test_quiet_chance.py`. The [planned checks](QuietChancePlan.md) compare integer counts for separate marginals, joint pairs with a counted absorbing state, and a graph omitting that state. Rational rounding supplies the independent transition table. All 131,072 length-17 words were checked against unrounded states using centered integer arithmetic. These calculations apply to one synthetic forcing law and seven specified grids.
