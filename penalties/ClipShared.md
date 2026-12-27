# A shared reference can change the robustness verdict

At gain 64, an endpoint error limit of **8.938 millionths** preserves the ordering of the two training penalties in our stress test. At 8.939 millionths there is a feasible perturbation that reverses it. Giving the two schedules separate reference values would already permit a reversal at the smaller radius.

The previous [sufficient bound](ClipPerturb.md) covered gains 60 to 64. Here we fix the gain at 64, keep the same 15° panel and compute the worst possible difference at that gain. We allow each predicted intensity to move independently before clipping. Each target may move too, but the same perturbed target must serve both predictors and both schedules at the same pair, site, direction and history.

| Endpoint radius in millionths | Minimum with shared target | Minimum with separate schedule targets | Groups helped by separating targets |
|---:|---:|---:|---:|
| 0 | 4.45853 × 10⁻⁹ | 4.45853 × 10⁻⁹ | 0 |
| 1 | 4.04974 × 10⁻⁹ | 4.04700 × 10⁻⁹ | 1,768 |
| 8.938 | 5.73130 × 10⁻¹³ | −6.43810 × 10⁻¹¹ | 1,752 |
| 8.939 | −2.92756 × 10⁻¹⁴ | −6.49942 × 10⁻¹¹ | 1,752 |
| 10 | −6.52504 × 10⁻¹⁰ | −7.29156 × 10⁻¹⁰ | 1,746 |

The difference is higher minus lower mean squared contrast error across 41,984 cells. A positive difference favors the lower penalty. Each of the 20,992 groups includes both schedules. The last column counts groups where separate targets strictly decreased the minimum. The figures concern mathematical signs, including differences too small to imply visible effects.

## Why only two target choices matter

Cap each endpoint in [0, 1/64] after perturbation. Its attainable readings form an interval. Subtracting two such intervals gives every possible wet-minus-dry contrast between their extreme differences.

Let t be a target contrast shared by both schedules. In each schedule, choose a higher-penalty contrast h as close as possible to t and a lower-penalty contrast l as far away as possible. For fixed h and l the contribution is

    (h − t)² − (l − t)² = h² − l² + 2(l − h)t.

This is affine in t. Its minimum over choices of h and l is concave because it is a pointwise minimum of affine functions. Summing over schedules preserves concavity. The minimum over the common target interval is therefore attained at an endpoint. We compare these two choices **after** adding the two schedules. Minimizing each schedule first would give the relaxed column.

Larger radii preserve every earlier feasible choice. We used integer bisection in billionths of a signal unit to locate the first nonpositive result on that grid. At the two adjacent radii the [implementation](clip_shared.py) reconstructs actual pre-clipping intensities for every minimizing group and checks the objective exactly. The [independent test](test_clip_shared.py) enumerates 2,048 integer fixtures including shared targets and clipping.

[Plan](ClipSharedPlan.md) · [Output](clip-shared.txt). Run `python -B penalties/clip_shared.py` and `python -B penalties/test_clip_shared.py`. Rows give the radius in billionths followed by the three result columns above.

These are exact calculations conditional on the computed binary64 signals. The model permits unrelated perturbations even at repeated inputs. It provides no evidence that a common renderer or physical sensor could realize the same pattern.

[Pairing update times](ClipPair.md) keeps the same reference and asks when exposure changes the ranking.
