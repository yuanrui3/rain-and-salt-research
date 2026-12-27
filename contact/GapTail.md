# Fewer entries can suffice when the final reading time is known

The [joined likelihood table](GapOdds.md) keeps an exponent k for each group of paths. In a chronological pass the initial errors need no longer be stored. At each current error pair we can sometimes merge several exponents too. The question is whether the remaining observations could change which world's weighted probability is smaller.

For prior π and final exponent j, the first weighted mass is smaller or tied when π ≤ (1−π)(3/2)ʲ. With h transitions left, j lies in [k−h,k+h]. For h positive the next increment is already fixed by the current error pair. Add that increment to k and use radius h−1 for a tighter interval. Neither calculation reads the next observation.

When the comparison cannot change over this interval, retain the smaller side's mass and propagate it under that world's transition probabilities. Keep checking legality for both worlds. All paths in this group have the same current error pair, so every new step has the same legality and probability factors for the whole group. A fixed side suffices for the final minimum even if a tie occurs. We retained transcript counts separately as a check.

## An unexpected cost of ties

The first rule committed to the first side if it was never larger, otherwise to the second if it was never larger. It always gave the correct error and count. Yet in **192 prefix comparisons** with equal priors the simple merged table had more entries than the unmerged one. No instance had more entries under the tighter bound than under the simple one.

The first example was (1,1,2,1) against (1,2,1,1). Unmerged sizes were 3, 2, 2, 3. Both merged variants ended at four. Paths with final error pair (0,0) and exponent zero carried both irreversible labels. Enumerating their prefixes confirmed that they had reached the same tie from different sides.

We repeated the tests assigning every tie to the first side. The second side now needs strict superiority as the smaller mass throughout the interval. Each new interval is contained in the preceding interval, since the realized increment was allowed. A prior commitment therefore agrees with the label computed from the current pair and exponent alone. This makes the merged entries a partition of the unmerged entries. The tighter interval preserves any label from the simple rule and can merge additional exponents. Thus the three sizes are nested at every step.

| Equal priors, disjoint ties | Peak unmerged | Peak simple | Peak tighter | Entry sums in the same order |
|---|---:|---:|---:|---|
| All length-four pairs | 10 | 7 | 6 | 61,088 / 59,008 / 57,424 |
| Neural 251 | 8 | 6 | 6 | 70 / 68 / 65 |
| Analytic 142 | 13 | 13 | 11 | 94 / 85 / 80 |
| Analytic 251 | 14 | 10 | 9 | 120 / 99 / 92 |
| Constant codes 1 and 2, length 128 | 256 | 130 | 128 | 16,512 / 8,448 / 8,322 |

The tie convention can also delay a merger. For the first analytic example the tighter peak rose from 9 to 11. The sums count occupied entries after every reading, including all 6,561 ordered pairs in the first row. They do not count bytes or elapsed time. These rules depend on a fixed prior and horizon. They cannot replace a reusable segment summary when the continuation is unknown.

* [Initial plan](GapTailPlan.md), [streaming calculation](gap_tail.py) and [original counts](gap-tail.txt).
* [Tie diagnostic](GapTiePlan.md), [independent prefix trace](gap_tie.py) and [both priors](gap-tie.txt).

[Clock and schedule controls](GapClock.md) separate elapsed steps from visible readings.
