# The influential pair contributed zero to the increase in squared byte drift

Before coverage, the frost input on pair 30 changed by about 0.646 code units at the lower weight and 0.833 at the higher weight, in absolute schedule drift of the weather contrast. After rounding the four inputs, both absolute drifts were **one code**. This pair accounts for just over three times the net increase in continuous squared drift because the other pairs collectively offset part of its contribution. Its contribution to the increase in squared code drift is zero.

[Retrospective protocol](Counts.md) · [Calculation](counts.py) · [Output](counts.txt) · [Original stage analysis](Path.md)

## What the published summaries determine

For one weather pair, let a and b denote the changes from early to late in the wet-first and dry-first frost codes. The drift is a−b. Before rounding we use the same units by multiplying frost by 255. If R is the [reported RMS](stages.txt) on n pairs in normalized units, the sum of squared drifts in code units is n(255R)². Only the rounded version must give an integer.

| Inputs | Lower weight | Higher weight | Increase |
|---|---:|---:|---:|
| Continuous, 164 pairs | 5.572435 | 5.663912 | 0.091477 |
| Continuous, omitting pair 30 | 5.155135 | 4.969740 | −0.185395 |
| Byte, 164 pairs | 23 | 34 | 11 |
| Byte, omitting pair 30 | 22 | 33 | 11 |

The omitted pair's continuous contribution is about 0.276872. Its share of the signed increase lies between 3.02667 and 3.02669 allowing 10⁻¹² RMS uncertainty. The byte totals are unique under that allowance. These differences of sums give neither the direction of an individual response nor its sign across schedules.

## Why counting changed branches is insufficient

The [original report](weather.txt) counts branches with any code change. When a = b ≠ 0 two changes contribute no input drift. The following ranges are sharp given just the two totals, 164 pairs, and the omitted pair's one squared code. They describe possible counts, without reconstructing any individual weather record.

| Weight | Changed branches | Pairs with a ≠ b | Pairs with a = b ≠ 0 | Are all changes of at most one code possible? |
|---|---:|---:|---:|---|
| Lower | 57 | 4–23 | 6–26 | Yes |
| Higher | 67 | 4–34 | 0–31 | No |

At the lower weight at least 29 pairs contain a change, but at most 23 pairs contribute a positive integer square. At least six pairs must therefore cancel. At the higher weight there must be a change of at least two codes somewhere. If every branch moved by zero or one code in magnitude, (a−b)² would have the same parity as the count of changed branches in that pair. The totals 34 and 67 have opposite parity.

## Verification and limits

Partition the total excluding pair 30 into positive squares. A positive absolute difference d in these partitions can come from one changed branch (d,0) or two (d+1,1). Each zero difference uses zero or two changes. With unit changes only, difference one costs one change and difference two costs two. Enumerate possible counts, allowing unused pairs to remain unchanged. Every construction fits the code range. An independent search starting from actual pairs of signed increments recovered the same sets of counts. Both matched exhaustive enumeration of 300 small summary cases.

Run `python penalties/counts.py`. The calculation uses two existing text reports. It changes no fit or score. Equal raw changes can still produce different material responses because coverage can differ between histories and shading is nonlinear. The [rounding residual](Precision.md) can reinforce or oppose continuous drift. These totals do not reveal where the four inputs lie relative to their thresholds. We specify a [separate sensitivity calculation](Offset.md) for that question.
