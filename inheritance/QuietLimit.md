# A delayed frost difference survives at 99 steps after failing at 96

In the [exact construction](QuietWindow.md) a pair agrees through K half-hour steps, differs at K + 1 and agrees again at K + 2. For this family in binary64, **99 is the largest K reproducing that pattern through K + 2**. It gives 49.5 hours of agreement before a different byte at hour 50. A search that stops at the first failure would miss this example.

We [specified](QuietLimitPlan.md) the enumeration after seeing the earlier sparse checks. Of K = 1 through 128, the matches are 1 through 95 and 99. The first failure precedes the first goal that rounds to the same number as the threshold. Testing the goal alone would miss rounding in the recurrence and readout.

```
matches 96 largest 99
exceptions 96 97 98 100 101 102 103 104 105 106 107 108 109 110 111 112 113 114 115 116 117 118 119 120 121 122 123 124 125 126 127 128
first collapsed goal 108
latest fixed state 105
```

## Why a finite enumeration covers this family

The exact goal decreases to the threshold as K increases because t = (3/4)^(K+1) decreases and t/(1 − t) increases with t. Take the two midpoints between the rounded threshold and its immediate binary64 neighbors. Both the exact threshold and the goal at 128 lie strictly inside those midpoints, as checked with rational arithmetic. Every larger K therefore supplies the same rounded goal and the same two starts. At K = 128 both bytes stay at 108 through step 160 and both states have reached fixed points. A deterministic update with that same goal cannot produce a later split.

Run `python -B inheritance/test_quiet_limit.py`. The [independent check](test_quiet_limit.py) uses integer division and midpoint parity to round exact positive ratios at each operation. It compares both states and codes at all 161 stamps per pair and checks the original vectorized packer through K + 2. The fixed-state index is the first n with both states unchanged at n + 1.

The bound is specific to these starts, goals, rounding and evaluation order. It supplies no general waiting time for deleting history. We [passed the K = 99 example through the material](QuietShade.md). A frost code measures a quantized output, with no test here of perceptual visibility or field weather.
