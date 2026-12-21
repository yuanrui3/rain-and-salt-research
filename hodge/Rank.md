# Losing the site labels inside two-by-two tiles

At twelve seconds, after the unmarked film had cleared, the split code preserved the analytic slope change better than either equal-size alternative on outgoing edges. Could we have certified that decision if we had retained the values of the change in each two-by-two tile but lost their exact locations?

**Neither win could be certified.** For each comparison there is a placement of the same reference values that favours the other code. The two codes face the same reference placement in each case. This tests a restriction on the evidence available to an evaluator. It does not overturn the [original registered scores](Results.md).

[Plan](RankPlan.md) · [Method](rank.py) · [Every comparison](rank.txt) · [Independent check](audit_rank.py)

## What the evaluator sees

Each 214-byte stream reconstructs the stamp-minus-omission change of slope. Keep those predictions fixed at their sites. Supply the reference changes in separate bags for east and north components within each tile. Keep repeated values and zeros. Assign each edge to the site that supplied its slope, including the one-site shift for incoming edges. Every comparison includes 208 east and 204 north components.

Below are differences of mean squared error in **millionths of squared slope**, first code minus second. Negative favours the first code. The last column gives each code its own best placement. This compares the distributions of their predicted changes with the reference distribution. It answers a different question from accuracy at the original sites.

| Time | Edge assignment | First minus second | Registered | Minimum | Maximum | Separate fits |
|---|---|---|---:|---:|---:|---:|
| 12 | out | Split − Direct | −0.3246 | −9.3410 | 8.4190 | −0.3606 |
| 12 | out | Split − Cosine | −0.3848 | −9.1726 | 7.3106 | −0.3989 |
| 12 | out | Cosine − Direct | 0.0601 | −10.5969 | 11.4985 | 0.0383 |
| 12 | in | Split − Direct | −0.0419 | −11.8499 | 10.6254 | −0.0763 |
| 12 | in | Split − Cosine | 0.0249 | −7.4932 | 7.7005 | 0.0424 |
| 12 | in | Cosine − Direct | −0.0667 | −13.1215 | 11.7374 | −0.1188 |
| 8 | out | Split − Direct | 0.6007 | −18.1064 | 20.2798 | 0.5297 |
| 8 | out | Split − Cosine | −1.4557 | −21.9953 | 15.8023 | −1.3288 |
| 8 | out | Cosine − Direct | 2.0564 | −15.8086 | 24.6006 | 1.8585 |
| 8 | in | Split − Direct | 1.8339 | −19.5242 | 19.8180 | 1.7653 |
| 8 | in | Split − Cosine | −0.3577 | −25.1230 | 16.9636 | −0.2401 |
| 8 | in | Cosine − Direct | 2.1916 | −18.5102 | 26.1262 | 2.0055 |

These twelve comparisons use the analytic material. Separate fitting happened to preserve all twelve orders. Across the entire replay, it reversed three orders at side two. All three favoured Cosine over Direct after separate fitting. They occurred with the fitted table on incoming edges at 12 and 13 seconds and with the neural material on outgoing edges at 12 seconds.

## How much could the missing locations matter?

For predictions a and b and one reference placement r, the difference in squared errors summed over edges is

    Σ(a² − b²) − 2 Σ r(a − b).

Within a bag, sort the reference values in the same order as a − b to minimize the difference. Exchanging an inverted pair increases the dot product by the product of their two gaps. Reverse the sort for the maximum. The same reference is used for both codes in either calculation. Each bag can attain its extreme simultaneously. Divide by 412 to report the mean. The two extrema are attainable, although intervening values need not all occur.

| Side | Certified order | Forced tie | Either order possible | Other | Separate fits reverse order |
|---|---:|---:|---:|---:|---:|
| 1 | 108 | 54 | 0 | 0 | 0 |
| 2 | 0 | 54 | 108 | 0 | 3 |
| 4 | 0 | 54 | 108 | 0 | 9 |
| 8 | 0 | 54 | 108 | 0 | 20 |
| 17 | 0 | 54 | 108 | 0 | 26 |

The 54 ties per side are zero controls at 2, 14 and 16 seconds. Each of the other 108 comparisons allows both signs once the tile side reaches two. Larger tiles contain all earlier placements. These are repeated checks of one synthetic trace. Times share states and comparisons share codes. The counts are neither independent samples nor failure probabilities.

The extremal placements may separate the two components of one slope, violate the original support or fail to generate the observed bit streams. A known displacement, support map or physical model could exclude them. The intervals describe what the listed marginal records alone can certify. Keep registered reference changes when assessing a codec for a repeat visit. No runtime, perceptual or real-world claim is tested here.

## Verification

Run `python -B hodge/test_rank.py`, `python -B hodge/rank.py`, `python -B hodge/audit_rank.py` and `python -B hodge/test_rank_text.py`. The first test enumerates 19,646 placements on invented inputs. The second prints the 810 comparisons in unscaled units. The audit checks the original 162 slope scores and every new interval using coordinate loops, a separate bit reader and the linear expression above. The main implementation constructs both placements and subtracts residual losses. The last test checks these tables.
