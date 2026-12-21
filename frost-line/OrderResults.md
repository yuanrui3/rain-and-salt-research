# Can a single frost blend rise and fall once?

**All six laboratory records admitted a blend that rose and then fell.** None admitted a blend that only rose or only fell throughout the record. A monotone function of the reported mean temperature also failed in both directions. Those results held at both tested allowances. The archive does not establish that the fitted blend fraction measures the amount of frost.

## What the experiment measured

[Spadaccia et al. (2023)](https://doi.org/10.1016/j.icarus.2023.115503) describe microscopic observations of frost thickness and morphology as well as optical measurements. The six [archived text files](https://doi.org/10.5281/zenodo.7681502) contain time, temperature, normalized polarization and reflectance, with reported spreads. They have no per-visit column for thickness. We can ask whether the optical means follow a simple trajectory. We cannot use these columns to check whether its peak coincides with the thickest frost.

We retained all 346 visits and the reported reflectances at 450, 550 and 750 nm. Each candidate blend interpolates between two fixed three-band values within one file. A pair of strictly separated visits in each comparison forces all three bands to vary in the same direction along a feasible line. We orient that line toward increasing reflectance. Its endpoints are free and need not match physical states of bare and fully covered material.

## A peak can have several possible locations

At each interior visit we tested whether the blend could stay level or rise up to that visit, then stay level or fall. Each test can choose its own line and values. A plateau can accommodate several labels. The counts describe compatible peak locations. They do not count distinct physical events or estimate their probabilities.

Every interval half-width was the larger of the reported standard deviation and an absolute floor. The first comparison used each file’s [first feasible grid floor](FloorResults.md) from the fit without time constraints. The second used 0.02 throughout. These are sensitivity checks. Neither allowance is a calibration.

| File | Interior visits | Separate bands at first floor | One blend at first floor | Separate bands at 0.02 | One blend at 0.02 |
|---|---:|---:|---:|---:|---:|
| CR_16 | 50 | 11 | 1 | 14 | 14 |
| CR_5 | 50 | 12 | 1 | 14 | 14 |
| mars_cold_16 | 61 | 12 | 9 | 13 | 13 |
| mars_cold_5 | 61 | 11 | 9 | 12 | 12 |
| mars_hot_16 | 56 | 7 | 7 | 12 | 12 |
| mars_hot_5 | 56 | 7 | 4 | 11 | 11 |

Of 334 possible peak labels across the files, independently varying the bands with a common peak admitted 60 at the first floors. Requiring one blend retained 31. The other 29 were ruled out by coupling the bands. At 0.02 both tests admitted the same 76 labels. The number of plausible peaks in the two CR files grew from one to fourteen each. Even when the order of change is consistent, its timing can be poorly determined.

Both versions rejected every single-valley alternative, every monotone time course and every monotone response to temperature. In particular the separate bands already rejected those alternatives. The line constraint explains none of these failures.

## Does a temperature lookup suffice?

We then [removed the monotonicity requirement](LookupPlan.md). A lookup can assign any blend fraction to a reported temperature, but must reuse it at every exact repetition within the file. This is a much weaker requirement than predicting a new visit.

| File | Distinct means / visits | Visits at repeated means | Lookup at first floor | Lookup at 0.02 |
|---|---:|---:|---|---|
| CR_16 | 51 / 52 | 2 | Fits | Fits |
| CR_5 | 52 / 52 | 0 | Fits | Fits |
| mars_cold_16 | 63 / 63 | 0 | Fits | Fits |
| mars_cold_5 | 63 / 63 | 0 | Fits | Fits |
| mars_hot_16 | 57 / 58 | 2 | Fails | Fits |
| mars_hot_5 | 56 / 58 | 4 | Fails | Fails |

Only eight visits shared a reported mean temperature with another visit in the same file. Three files offered no repeated inputs at all. In mars_hot_16 the 750 nm intervals alone conflicted at the first floor. In mars_hot_5 each band had a conflict at a repeated input at both floors. The [counts](temperature.txt) do not imply that all three conflicts occurred at the same temperature.

This distinguishes a calibration problem from a memory claim. A deterministic function of the recorded temperature alone cannot fit the last file under either tolerance. Equal reported means can hide different temperature distributions, frost structures or contributing replicates. These records contain no matched action branches or deliberate reordering of the same weather inputs. They cannot isolate memory, establish which additional variable is missing, or validate a local shading normal.

## Why the order test works

Write i ≼ j if the blend fraction at i must not exceed that at j. In each band, raise the lower endpoint at j to the largest lower endpoint among its predecessors, including j. Lower the upper endpoint at i to the smallest upper endpoint among its successors, including i. Every ordered solution must satisfy these tighter intervals. If a band becomes empty, a predecessor and a successor already conflict. Otherwise choosing the tightened lower endpoints solves the independent band problem.

For the joint test, ask whether a single line meets all the tighter boxes. This suffices because all three slopes along that line are positive. Parameterize the segment between the extreme witness points. At each visit choose the earliest parameter that reaches all three tightened lower endpoints. Such a parameter still lies below every upper bound because that visit has a witness on the segment. The tightened lower endpoints are ordered along every required comparison, so the chosen parameters are ordered too. Equal inputs can be enforced by including both comparisons.

The [implementation](order.py) checks the propagated bounds against direct enumeration, reverses the record and verifies ordered points in the original boxes. The [lookup](temperature.py) instead intersects all boxes at each repeated temperature. We checked its exclusions by direct pair comparison. Both methods use the earlier [independent line certificates](check.py). On four invented visits, [exhaustive enumeration](test_order.py) verified feasibility and the extreme attainable values for 10,368 combinations of integer intervals and order constraints. Rounding any feasible scalar assignment down preserves the order and integer bounds in that check.

## Reproduction

[Analysis plan](OrderPlan.md) · [Order counts](order.txt) · [Follow-up plan](LookupPlan.md) · [Temperature counts](temperature.txt)

From the repository root run `python -B frost-line/test_order.py`, `python -B frost-line/test_temperature.py` and `python -B frost-line/test_order_report.py`. To repeat the measurements, run `python -B frost-line/order.py SOURCE` and `python -B frost-line/temperature.py SOURCE` with the six version 1 files in SOURCE. These scripts check the [file hashes](inputs.txt). The offline suite verifies manufactured examples and the reported totals.

Derived counts from S. Spadaccia, L. Patty, N. Thomas and A. Pommerol, [Zenodo 7681502, version 1](https://doi.org/10.5281/zenodo.7681502), 2023, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No raw observations are reproduced.
