# A constant correction cannot reconcile all twelve surveys

Two methods estimated how much the volume above a reference level changed as a tractor crossed a forest plot. Even after subtracting any fixed offset between the methods, their disagreement about the changes from one visit to the next must have had a **root mean square of at least 11.72 litres** across the eleven intervals. On the shorter list of visits in the published volume table, the corresponding lower bound is **zero**.

These statements use the dispersion of the paired differences reported for the UAT plot by [Ferenčík et al. (2022), §§2.3, 2.7, 2.8 and 3.4, Tables 9–10](https://doi.org/10.3390/f13070976). The authors compared a surface reconstructed from photographs with a manual estimate from two cross sections. The measurements cover the same plot differently. The disagreement cannot be assigned to either method as error.

![The 11 consecutive comparisons require at least 11.72 L RMS disagreement. Skipping the surveys at passes 2, 3 and 4 removes that lower bound.](visits.svg)

## The two visit lists

The authors recorded passes 1, 5, 10, 15, 20, 25, 30, 35 and 40 on all plots, with three extra visits after passes 2, 3 and 4 on UAT. The [Table 9 transcription](../traffic/volumes.csv) includes the nine common visits and the initial surface. Table 10 gives 12 paired differences, with a mean of 65.25 L and a sample standard deviation of 44.903 L. We condition on those 12 values corresponding to the 12 post-pass visits. We exclude the initial surface as a visit in every comparison.

Let eᵢ be the manual estimate of volume reduction since baseline minus the photographic estimate at visit i. The disagreement about the change from i to j is eⱼ − eᵢ. The baseline and any constant correction cancel. We give each selected pair equal weight. Two consecutive visits can span different numbers of passes.

| Visit pairs | Count | Smallest possible RMS (L) | Largest possible RMS (L) |
|---|---:|---:|---:|
| Every pair of post-pass visits | 66 | 63.502 | 63.502 |
| Consecutive visits in the full record | 11 | 11.722 | 89.038 |
| Consecutive post-pass visits in Table 9 | 8 | 0.000 | 103.707 |
| Consecutive visits at passes 10, 20, 30 and 40 | 3 | 0.000 | 158.875 |

These are sharp limits using only the count, mean and sample standard deviation, at the printed SD. They do not reconstruct the actual paired readings. Allowing half a unit of rounding in the last digit of the SD puts the full consecutive RMS between 11.7219 and 89.0387 L, rounded outward. Every interval could have contributed or the discrepancies could have been concentrated. In particular, if one unlisted observation at pass 2 accounts for the variation around an otherwise constant series, both shorter lists show perfect agreement about changes. That example satisfies the moment constraints. We do not claim it fits the underlying records or the published scatterplot.

## Why a lower bound disappears

Represent each of the 12 visits as a vertex. Join the pairs being compared. Put the centered discrepancies into a vector x. Its squared length is 11 times the sample variance. The sum of squared discrepancies over edges is xᵀLx, where L is the graph Laplacian. On the subspace of vectors with zero sum, the extreme eigenvalues of L give the smallest and largest possible ratios of these two sums. Multiplying by 11 times the sample variance and dividing by the edge count converts each ratio to a mean square.

For all pairs, every eigenvalue on that subspace equals 12. The RMS is therefore √2 times the sample SD. For the full path the ratio of mean squared successive differences to sample variance is the [von Neumann ratio](https://doi.org/10.1214/aoms/1177731677). A path of m visited vertices has eigenvalues 2 − 2 cos(kπ/m) for k from 0 through m − 1. The endpoint modes among the nonconstant cosines attain the extreme values for the full path. Omitting a visit leaves an isolated vertex in the twelve-dimensional problem. One can put the variation between components while keeping every compared pair equal. For the maximum, put the highest-frequency path mode on the selected visits and zero centered discrepancy elsewhere.

The extra visits supply information about the complete measurement record. The lower bound cannot establish an error at any particular return, how the soil changed between measurements, or whether the update schedule of a simulator is correct. That last question requires holding the observations fixed while changing the computation.

## Reproduction

[Fixed calculation](Plan.md) · [Full numerical output](results.txt) · [Analytic bounds](bounds.py) · [Independent check](verify.py)

Run `python -B traffic-spectrum/bounds.py`, `python -B traffic-spectrum/verify.py` and `python -B traffic-spectrum/test_report.py` from the repository root. We checked a common choice of moments against the printed standard error, mean and t statistic. We compared all 44 projected eigenvalues from incidence matrices with the analytic spectra and directly evaluated eight constructed histories attaining the endpoints. These are deterministic bounds, without a sampling model or significance claim. Rebuild the diagram with `python -B traffic-spectrum/figure.py` and check it with `python -B traffic-spectrum/test_figure.py`.

Derived from M. Ferenčík, Z. Dudáková, M. Kardoš, M. Sivák, K. Merganičová and J. Merganič, [Forests 13, 976](https://doi.org/10.3390/f13070976), © 2022 the authors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We converted the summary statistics from cubic metres to litres and computed bounds on differences of changes.
