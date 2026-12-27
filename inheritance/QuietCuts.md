# Counting frost differences without replaying a weather block

For this single code interval, all 131,072 weather words reduce to 5,744 distinct answers **as functions of the starting pair** in exact arithmetic. At 12 fractional bits there are 5,542 such functions and at three bits only 71. Each function counts how many of the 18 readings differ. It says nothing about the order of those differences or how to continue the simulation.

## Which starts straddle a reading?

Use the [17 common updates](QuietOrder.md). Every composed update is monotone in the initial state. Each nonconstant midpoint decision therefore switches on at one initial value. Call that value a cut. For starts l ≤ h the count is the number of cuts in (l,h], including repeated cuts. Two searches in a sorted list give the answer. A cut exactly at the largest possible start counts. A decision already on at zero is constant and contributes no cut.

In exact arithmetic the state after t steps starting at x is (3ᵗx + z)/4ᵗ with z initially zero. For the next binary goal g replace z by 3z + 4ᵗg. Solve for the x that reaches one half. On a fixed grid, use integer goal G and propagate threshold k backward. The least integer input i reaching k satisfies 3i + G ≥ 4k − 2 + (k mod 2), since a tie rounds to k only for even k. Drop a threshold once every input or no input qualifies.

Two different sorted multisets can always be distinguished. Take the first cut with different multiplicity and query from zero through that cut. Earlier contributions agree. This proves the count of distinct answer functions without comparing all pairs of real numbers.

## Storage trade-off

Columns give fractional bits (0 denotes exact), mean and maximum list length, mean and maximum number of distinct cuts per word, and number of distinct multisets.

```
0 407729/65536 10 407729/65536 10 5744
3 131067/32768 11 196607/65536 4 71
12 407145/65536 10 407135/65536 10 5542
```

Storing each positive cut minus one takes three or twelve bits respectively. With four length bits and space for the observed maximum, the direct lists need 37 or 124 bits. Both exceed the original 17 weather bits. An index into a complete shared dictionary would need only 7 or 13 bits, excluding the dictionary itself. The list may help when many start pairs share a block. We have no timing measurement. [Exact continuation](QuietContinue.md) can require all the weather bits.

Run `python -B inheritance/test_quiet_cuts.py` for the [planned checks](QuietCutsPlan.md). Independent reverse tables verify every prefix cut, and direct replay checks selected words at thresholds, neighbors, endpoints and equal starts.
