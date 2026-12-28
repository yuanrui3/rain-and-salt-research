# How much did the two scores differ between crossings?

Under independent timing, the [eleven changes in ranking](ClipRegion.md) divide the gain range into twelve regions. **Only four of the twelve contained even one gain where the RMS contrast errors differed by more than one millionth.** Three regions never exceeded one hundredth of a millionth. Counting crossings alone obscures the size of the differences.

| Timing | Regions | Exceed 10⁻¹⁰ | Exceed 10⁻⁸ | Exceed 10⁻⁶ |
|---|---:|---:|---:|---:|
| Matched | 2 | 2 | 2 | 2 |
| Independent | 12 | 12 | 9 | 4 |
| Opposite | 9 | 9 | 9 | 5 |

Each count means the absolute difference exceeds the threshold somewhere inside that region. All decisions were resolved. The regions have different widths. These counts do not estimate probabilities or visibility.

## One example per region

Number regions in increasing gain order, separately for each timing rule. The difference is higher minus lower RMS contrast error in the original signal units. Negative favors the higher penalty. Each gain illustrates the largest of the three listed thresholds exceeded in its region. These examples need not maximize the difference.

| Timing | Region | Threshold | Gain | Difference |
|---|---:|---:|---:|---:|
| Matched | 1 | 10⁻⁶ | 24.072576627 | -1.007159e-6 |
| Matched | 2 | 10⁻⁶ | 63.999526499 | 1.176558e-5 |
| Independent | 1 | 10⁻¹⁰ | 7.191212724 | -2.314221e-9 |
| Independent | 2 | 10⁻⁸ | 8.280567231 | 7.263879e-8 |
| Independent | 3 | 10⁻⁸ | 8.690312096 | -8.960214e-8 |
| Independent | 4 | 10⁻⁸ | 8.839798676 | 2.133536e-8 |
| Independent | 5 | 10⁻⁶ | 18.966243340 | -1.000337e-6 |
| Independent | 6 | 10⁻⁸ | 20.193520555 | 1.333206e-8 |
| Independent | 7 | 10⁻⁶ | 20.841306437 | -1.000814e-6 |
| Independent | 8 | 10⁻¹⁰ | 21.628854802 | 6.107055e-10 |
| Independent | 9 | 10⁻¹⁰ | 21.678547135 | -4.080084e-10 |
| Independent | 10 | 10⁻⁸ | 21.736226211 | 1.044363e-8 |
| Independent | 11 | 10⁻⁶ | 23.899288662 | -1.002756e-6 |
| Independent | 12 | 10⁻⁶ | 63.999526499 | 1.142136e-5 |
| Opposite | 1 | 10⁻⁶ | 9.168048736 | 1.003770e-6 |
| Opposite | 2 | 10⁻⁸ | 9.380446686 | -1.305168e-8 |
| Opposite | 3 | 10⁻⁸ | 9.599697927 | 6.343927e-8 |
| Opposite | 4 | 10⁻⁶ | 18.700134115 | -1.017205e-6 |
| Opposite | 5 | 10⁻⁶ | 20.088204294 | 1.006208e-6 |
| Opposite | 6 | 10⁻⁸ | 20.928919175 | -1.901614e-8 |
| Opposite | 7 | 10⁻⁸ | 22.188951686 | 1.443166e-8 |
| Opposite | 8 | 10⁻⁶ | 23.026617072 | -1.003382e-6 |
| Opposite | 9 | 10⁻⁶ | 63.999526499 | 1.109409e-5 |

## How to exclude a larger difference

Let A and B be the two mean squares. For a positive margin h, the absolute difference of their square roots exceeds h exactly when A + B − h² exceeds 2√(AB). This follows by squaring the absolute difference. Since the right side is nonnegative, test both conditions

    A + B − h² > 0
    (A + B − h²)² − 4AB > 0.

Each mean square is quadratic on a piece of the reciprocal gain axis. We use exact rational arithmetic on the computed binary64 inputs. A positive example needs only a single substitution. To prove exclusion, we express the quadratic and quartic tests in the Bernstein basis. The basis weights are nonnegative and sum to one. If every coefficient of either test is nonpositive on a piece, the two strict inequalities cannot hold together there. Otherwise we subdivide, with the [planned limit](ClipMarginPlan.md) of 30 levels. Each narrow bracket around a crossing was separately checked against the smallest margin. This avoids classifying an uncertain sliver by a rounded root.

Run `python -B penalties/test_clip_margin.py`. The [driver](test_clip_margin.py) checks examples using a separate scalar material evaluation. Each row gives timing ID 0, 1 or 2, region, three decision flags in table order, gain and signed difference. The [input reconstruction](margin_inputs.py), [interval partition](margin_regions.py) and [polynomial checks](clip_margin.py) include coefficient identities, equality and an interior-only example.

The comparison reuses the same 164 synthetic pairs. No threshold is calibrated to a human observer.

[Conditioning timing on the storm](ClipAllocation.md) tests what a pooled schedule table can establish.
