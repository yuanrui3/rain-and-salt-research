# Keeping the last frost observations changes the question

A reported spread of zero forced an exact fit in the [original frost test](Results.md). What if we retain every visit and allow a small absolute error instead? At a floor of **0.005 reflectance units**, one scalar blend of two fixed spectra fit the four MGS-1 records separately and failed on both CR records. At **0.010** one CR record also fit. These scales illustrate sensitivity. We have no evidence that either is the camera's actual uncertainty.

This is a retrospective calculation on the same six files. It retains all 346 time records, including the 60 visits with zero reported spread. Each band and visit supplies an interval centered at the measured mean. A fit requires one straight line per file in the space of the three reflectances. A separate point on that line can explain each visit.

## How much room does a blend need?

We [fixed three rules](FloorPlan.md) before computing these thresholds. Under **floor**, the interval half-width is the larger of the reported standard deviation and a common allowance e. **Zeros only** leaves every positive deviation unchanged and replaces zeros with e. **Uniform** uses e at every visit regardless of reported variation.

Each cell is a feasible upper bound on the minimum e, rounded **up** to six decimals. The true threshold for the given decimal inputs lies less than 0.000002 below the displayed value. The [full table](floors.txt) gives each rejecting and accepting grid index, to be divided by 1,048,576.

| File | Floor | Zeros only | Uniform |
|---|---:|---:|---:|
| CR_16 | 0.009923 | 0.010468 | 0.015704 |
| CR_5 | 0.010043 | 0.011451 | 0.015968 |
| mars_cold_16 | 0.002162 | 0.002497 | 0.005448 |
| mars_cold_5 | 0.001536 | 0.001536 | 0.006291 |
| mars_hot_16 | 0.000373 | 0.000373 | 0.002759 |
| mars_hot_5 | 0.000332 | 0.000332 | 0.002332 |

At any fixed e the floor includes both other rules' intervals. The required floor was strictly smaller than the uniform allowance in all six files. It was strictly smaller than the zeros-only allowance in both CR files and mars_cold_16. For the other three files, the two thresholds fell in the same grid cell. The data here do not distinguish equality from a smaller difference.

## Three plausible band pairs can still disagree

At 15 of the 18 rejecting grid points, at least one two-band projection already ruled out the blend. All three exceptions were in **mars_hot_5**, one for each rule. This is one laboratory record examined three ways.

![Minimum accepted grid indices for mars_hot_5 under the floor rule. The three band pairs fit at 246, 263 and 304. The common blend fits at 348.](floor.svg)

For example, with the floor rule every two-band projection fit by e = 304/1,048,576. The three bands together still failed at 347/1,048,576. The difference between the joint threshold and the largest pair threshold is between 43 and 45 grid units. For zeros only the same bounds apply. For uniform tolerance the gap is between 41 and 43 grid units. Each comparison uses the full record. The [secondary design](DirectionPlan.md) was written after observing the three exceptions and before measuring these gaps.

The three pairwise lines could even share a direction at each rejecting point. Call the bands X, Y and Z, in wavelength order. If Y = aX + b and Z = cY + d, the direct X-to-Z line must have slope ca and intercept cb + d. Independent lines can agree on slope and still disagree on intercept. For the floor example we found compatible slopes where the possible direct and composed intercepts were separated by 0.00033008 reflectance units. This is a gap at one selected direction. The [joint test](geometry.py) separately rules out **all** lines at this tolerance.

The [direction check](directions.py) first finds two visits ordered strictly in all bands, forcing positive slopes. For each pair, every rectangle bounds the intercept above and below for a fixed slope. Comparing all lower bounds to all upper bounds gives the exact interval of feasible slopes. We checked whether the product of the two indirect intervals overlaps the direct interval. A separate check kept only two-edge cycle constraints in inverse slope coordinates. They agreed for all three cases. The [diagnostic table](directions.txt) records the gap for the selected direction, without claiming a minimum over possible directions.

## What the test can establish

The [calculation](floor_fit.py) uses exact rational arithmetic and bisection. Each accepting endpoint has an explicit point on one line inside every box. Each rejecting endpoint has incompatible inequalities in every orientation, checked by separate elimination. We reversed the time order and rebuilt the intervals to confirm the brackets. The projection checks use an independent slope calculation.

The study uses **archived means** at 450, 550 and 750 nm, including a near-infrared band. The file suffixes indicate polarimetric geometry. Each blend is free to vary across visits and each file has its own endpoints. A fit does not validate a law of frost growth, transfer to a temperate windshield, a shading normal, a specular parameter or a visible improvement. The practical lesson for a three-channel material is to test a common blend and the actual measurement tolerances together.

## Reproduction

Run `python -B frost-line/test_floor.py`, `python -B frost-line/test_directions.py` and `python -B frost-line/test_floor_report.py` for the offline geometry and evidence checks. With the six unmodified source files in SOURCE, run `python -B frost-line/floor_fit.py SOURCE` and `python -B frost-line/directions.py SOURCE` to reproduce the two tables. The [original reader](measure.py) checks all file digests. No raw observations are included.

Derived thresholds and feasibility checks from S. Spadaccia, L. Patty, N. Thomas and A. Pommerol, [Zenodo 7681502, version 1](https://doi.org/10.5281/zenodo.7681502), 2023, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [laboratory study](https://doi.org/10.1016/j.icarus.2023.115503) for the experimental context.
