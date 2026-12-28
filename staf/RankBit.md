# What can a reliable timing label save?

If the physical update schedule is known, seven selected bytes and a two-bit label distinguish both weather orders throughout the sampled timing study. Without metadata even the full panel can match. This comparison covers every shared exposure gain within 1,000 parts per million of unity, with a further independent 1% error per linear brightness before byte rounding.

| Stored metadata | Timed pairs still compatible with the labels | Minimum raw bytes | Minimum designs | Total bits | Padded bytes |
|---|---:|---:|---:|---:|---:|
| None | 230,400 | Impossible | 0 | — | — |
| Was the reading at 225 seconds? | 156,672 | 12 | 133 | 97 | 13 |
| Was the update continuous? | 128,000 | 9 | 45 | 73 | 10 |
| Both bits | 87,040 | 8 | 2 | 66 | 9 |
| Which of five reading times? | 46,080 | 11 | 28 | 91 | 12 |
| Which of three update schedules? | 76,800 | 7 | 34 | 58 | 8 |

We attach the label to each record. If two explanations predict different labels they cannot describe the same observation. For the remaining pairs, the same raw positions must work for every group. A label records a known property of acquisition or simulation. Its value cannot depend on weather order.

The full schedule label leaves more comparisons than the full time label, yet needs four fewer raw bytes. The number of pairs alone does not determine how many measurements distinguish them. The [first design](rank-bit.txt) with schedule supplied uses positions 2, 3, 4, 6, 22, 41 and 61 in the panel, where position equals four times the site index plus the lamp index. Both start at zero.

The [plan](RankBitPlan.md) fixes the two binary partitions from the [full panel check](RankBand.md). The [search](rank_bit.py) retains the constraints for each rule at every gain event. The [independent check](rank_bit_check.py) reconstructs eligible comparison pairs separately, verifies a finite set of constraints by direct rounding, rejects smaller sizes and inverts the gain conditions for each first solution. See the [verification counts](rank-bit-check.txt).

The labels are assumed reliable. Costs exclude the common model, calibration and position table. The comparison uses the same inspected synthetic histories, 16 surfaces and five times. It does not cover times between readings or arbitrary encodings.
