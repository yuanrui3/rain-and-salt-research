# Can a table of squared errors reveal cancellation?

**Sometimes the table already contains enough information.** In the [exposure experiment](WindowResults.md), the simulator computed signed errors before pooling them. The [archive](window.txt) kept four squared components for each target. Those four numbers per target certify partial cancellation in seven of 24 comparisons per material. Keeping only the pooled RMS would certify three. The archive cannot reconstruct the signed images.

## Which errors cancel?

Write B for the exposure average using eight-bit frost, C for the continuous-frost average and G for the continuous-frost image at closing time. Each contains four rows and 64 simultaneous channels. The closing error E = B − G is the sum of the matching error M = B − C and temporal change T = C − G. A negative mean product of M and T reduces the squared closing error below the sum of their squared lengths. It need not reduce that error below either term alone.

For one component let x and y be the RMS values of E and M. Cauchy–Schwarz gives

    −xy − y² ≤ mean(M T) = mean(M E) − y² ≤ xy − y².

This also works for the pooled arrays. The [four components](window_scores.py) are orthogonal in the original row space, so their products add. Applying the upper bound separately before summing can only tighten it, since the sum of xy across components is at most the product of the pooled RMS values. For unrestricted arrays the bounds can be attained by aligning or opposing the two vectors separately within each component. The actual ice model may impose additional constraints.

## Which upper bounds are strictly negative?

Each row lists all qualifying duration indices k. Each test includes all 12 original pairs. Both materials gave the same lists on the same inputs.

| Exposure | Pooled RMS alone | Four components | Interaction alone |
|---|---|---|---|
| 90 s | 5 | 4, 5, 6 | 2, 3, 4, 6, 7, 9, 10, 13, 14 |
| 120 s | 5, 6 | 4, 5, 6, 7 | 3, 4, 6, 7, 10 |

The first two columns bound the same pooled product. The last column asks a different question about the change in the weather effect across schedules. Unlisted cases remain unresolved by that test. The instantaneous control has T = 0 by definition.

For example, at k = 4 and 120 seconds the analytic closing error exceeded the matching error. Yet the component lengths require enough temporal change to force a negative product. The identity 2 mean(M T) = mean(E²) − mean(M²) − mean(T²) explains why. The excess of squared errors was about 0.222117 billionths. Summing the squared differences of component lengths puts the temporal mean square above 0.22267 billionths.

This retrospective audit uses no additional storms. The [checker](signed_bounds.py) allows 10⁻¹² relative error in printed magnitudes and energies. All strict conclusions also survive a separate stress test that moves every entry of B, C and G by up to 10⁻¹⁰, the [replay comparison tolerance](study.py). This is a sensitivity calculation. Agreement between two implementations cannot guarantee accuracy to that tolerance. Retain signed channels if the spatial pattern or the exact product matters.
