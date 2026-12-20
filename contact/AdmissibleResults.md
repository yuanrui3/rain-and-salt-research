# A plausible drying history can disagree with the probe

**With both depths recorded and errors bounded by 1/256 mm, requiring the prediction to explain the readings added no error at any of the 13 probe positions.** Every set of possible histories was connected. Choosing a single physical history instead of an arbitrary roughness map did increase the error at all 13 positions, by 1.33 × 10⁻⁹ to 7.68 × 10⁻⁸ RMS.

[Protocol fixed before evaluation](https://github.com/yuanrui3/rain-and-salt-research/blob/3a978f86fd3db34256a597103a6c7ee4892b5fed/contact/Admissible.md) · [All 260 reports and errors](admissible.txt) · [Groups, two-point sets and every maximum](admissible_summary.txt)

## What changed between the predictions?

Consider a stamped patch covered by a thin film of water. The total water lost is known. The fraction lost on the left ranges from zero to one. We call each allocation a history. The probe averages nine sites, with up to a centimetre of horizontal position error unless the centre is known. The target is the change in roughness caused by stamping, over the same 221 sites in every history.

For each archived reading we minimize the largest root mean square error over histories compatible with that reading. We give the predictor three different choices.

* **Map** allows any signed roughness map. Averaging the maps at the two extreme possible histories is optimal.
* **Path** must choose one history on the physical drying path. Its roughness map balances the distances to the two extremes.
* **Consistent** must also choose a history that explains the reading. If the balanced history falls in a gap, we check the closest feasible history on each side.

![At −6 cm, the best single history falls inside the allowed interval for both readings, in a gap for one final depth, and between two isolated points for another.](admissible.svg)

These are three distinct observations, each selected earlier to maximize ambiguity in the allocation of drying. They are not repeated measurements of a single event. The displayed error ratios are rounded. Each compares Consistent with Map.

In the middle row, the final reading permits [0, 1/4] or [8/9, 1]. The Path optimum near 0.501 fits neither interval. Choosing 1/4 instead raises the worst-case error from 0.000595 to 0.000892. In the bottom row only 0 and 8/9 remain possible. Choosing either incurs the full distance between their two maps in the worst case. Map incurs half of it.

## How often did the constraints matter?

Across these 260 constructed reports, 45 determined the history exactly. All three errors then vanished. Of the other 215, 176 had an increase above 10⁻⁹ RMS from Map to Path. The largest ratio of Path to Map was **1.000205385**, an increase of about 0.021%. This maximum occurred for 86 reports, including Final at −6 cm with e = 1. The analytic upper bound is 1.2.

Requiring consistency increased error above the same threshold in 48 of the 56 disconnected sets. A gap need not matter if the balanced history lies outside it. The largest ratio of Consistent to Map was **2**, attained for exactly the 16 two-point sets below. At zero additive error the uncertain probe position can still allow two distinct histories.

| Report | e | Centres with exactly two isolated histories (cm) |
|---|---:|---|
| Final | 0 | −6, −5, −4, −3, −2, −1, 2 |
| Change | 0 | −1, 2 |
| Moved | 0 | −6, −5, −4, −3, −2, −1, 0 |

## All settings

Each setting covers 13 centres. The per-reading error bound e is in units of 1/256 mm. Levels keeps both depths, Final keeps the last depth and Change keeps their difference. These three assume the same unknown displacement at each reading. Moved allows the displacement to change before differencing. Located keeps just the final depth at a known position.

Singletons count as connected and have zero diameter. The two increase columns count only positive-diameter cases above 10⁻⁹ RMS. We group all differences at or below that threshold as below resolution. The last column counts sets with exactly two isolated points.

| e | Report | Connected | Disconnected | Zero | Positive | Map to Path | Path to Consistent | Two points |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | Levels | 13 | 0 | 0 | 13 | 13 | 0 | 0 |
| 1 | Final | 6 | 7 | 0 | 13 | 13 | 6 | 0 |
| 1 | Change | 13 | 0 | 0 | 13 | 13 | 0 | 0 |
| 1 | Moved | 7 | 6 | 0 | 13 | 13 | 0 | 0 |
| 1 | Located | 13 | 0 | 0 | 13 | 13 | 0 | 0 |
| 0 | Levels | 13 | 0 | 13 | 0 | 0 | 0 | 0 |
| 0 | Final | 6 | 7 | 6 | 7 | 7 | 7 | 7 |
| 0 | Change | 9 | 4 | 9 | 4 | 4 | 4 | 2 |
| 0 | Moved | 4 | 9 | 4 | 9 | 9 | 9 | 7 |
| 0 | Located | 13 | 0 | 13 | 0 | 0 | 0 | 0 |
| 1/4 | Levels | 13 | 0 | 0 | 13 | 3 | 0 | 0 |
| 1/4 | Final | 6 | 7 | 0 | 13 | 9 | 7 | 0 |
| 1/4 | Change | 10 | 3 | 0 | 13 | 4 | 2 | 0 |
| 1/4 | Moved | 4 | 9 | 0 | 13 | 9 | 9 | 0 |
| 1/4 | Located | 13 | 0 | 0 | 13 | 1 | 0 | 0 |
| 4 | Levels | 13 | 0 | 0 | 13 | 13 | 0 | 0 |
| 4 | Final | 9 | 4 | 0 | 13 | 13 | 4 | 0 |
| 4 | Change | 13 | 0 | 0 | 13 | 13 | 0 | 0 |
| 4 | Moved | 13 | 0 | 0 | 13 | 13 | 0 | 0 |
| 4 | Located | 13 | 0 | 0 | 13 | 13 | 0 | 0 |
| all | All | 204 | 56 | 45 | 215 | 176 | 48 | 16 |

We omitted ratios for the 45 zero-diameter cases. No additional positive-diameter case had Map error at or below 10⁻¹⁰. The [summary file](admissible_summary.txt) lists every centre attaining either maximum at nine decimal places.

These counts describe the single observation saved for each [original diameter comparison](PositionResults.md). Alternative observations could have the same diameter and a different feasible set. This analysis does not estimate probabilities, the largest penalty over all possible readings, visible shading error or how well a learned model would perform.

## Reproduction

From the repository root, run `python -B contact/admissible_report.py`. Each row gives e, centre, mode, feasible intervals, the three maximum errors in Map, Path and Consistent order and the last two predictions as history parameters. A colon separates the endpoints of a closed interval. Commas separate intervals.

Run `python -B contact/verify_admissible.py` for [independent scalar evaluation](verify_admissible.py), exact interval checks, chord projection and a separate constrained search on every feasible component. Run `python -B contact/admissible_summary.py`, `python -B contact/plot_admissible.py` and `python -B contact/test_admissible_report.py` for counts, figure and claim checks.
