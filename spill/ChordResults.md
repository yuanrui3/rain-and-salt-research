# How much does unit-normal geometry buy?

**Most of the reduction in the largest centered normal bound came from the input multiplier.** Accounting for the product reduced the bound from 0.483478 to 0.315968. Converting slope distance to a chord on the unit sphere reduced it further to 0.312098. The largest sampled chord was 0.063144. Substantial uncertainty remains.

[Follow-up design published before calculating the new bounds](https://github.com/yuanrui3/rain-and-salt-research/blob/fcb56b34b1a3fc3740f4dc4319f369dcc47a6ecb/spill/ChordPlan.md) · [Original test](ResponseResults.md) · [Full precision and decisions](chord.txt)

![Normalization shortens the chord between two opposite slopes. In the centered comparison most of the reduction comes from bounding the product.](chord.svg)

## What changed in the calculation?

The two inputs have the same coordinates, phase and mask. The smaller input is at least 1−d times the larger. Each learned correction is clamped and multiplied by its input. If the input difference is t, the smaller multiplier cannot exceed 1−t. Using that fact gives a tighter product bound. We still allow the two slope coordinates to reach their individual maxima at different values of t, so their combined bound can be loose.

A normal is the direction of the vector formed by two slopes and a vertical component of one. For a slope separation at most s, the angular separation is greatest when the slopes are opposite and have length s/2. This gives a chord bound of 2s/√(4+s²). The geometry affects normals only. See the [derivation](ChordPlan.md#from-slopes-to-unit-normals).

## Results on the existing weights

The product calculation lowered all 16 original capped estimates, with no ties. The chord step lowered all eight normal bounds, with no ties. Neither step raised any limit. Some strict improvements disappear at six decimal places. Decisions use exact rational comparisons of squared bounds.

* **Roughness.** Against the stronger benchmark 0.48 + 0.18 d, absolute paths gave three strict improvements and one tie. Centered paths gave four strict improvements. At d = 1/2 the centered estimate now gives 0.489305, below 0.57. The earlier centered calculation had given 0.648610.
* **Normals.** Both estimates beat the chord ceiling in all four cases. The product calculation already did so in all eight rows. The geometry step tightened those bounds without changing whether they beat the ceiling.

| Paths | d | Channel | Original | Product | Final | Benchmark | Probe |
|---|---|---|---:|---:|---:|---:|---:|
| absolute | 1/1024 | roughness | 0.002069 | 0.002068 | 0.002068 | 0.480176 | 0.000609 |
| absolute | 1/1024 | normal | 0.001798 | 0.001797 | 0.001797 | 0.569390 | 0.000160 |
| absolute | 1/64 | roughness | 0.033110 | 0.032754 | 0.032754 | 0.482812 | 0.009747 |
| absolute | 1/64 | normal | 0.028771 | 0.028394 | 0.028391 | 0.569390 | 0.002535 |
| absolute | 1/8 | roughness | 0.264878 | 0.242081 | 0.242081 | 0.502500 | 0.077712 |
| absolute | 1/8 | normal | 0.230166 | 0.206027 | 0.204942 | 0.569390 | 0.018682 |
| absolute | 1/2 | roughness | 0.660000 | 0.570000 | 0.570000 | 0.570000 | 0.295436 |
| absolute | 1/2 | normal | 0.569390 | 0.478888 | 0.465724 | 0.569390 | 0.063144 |
| centered | 1/1024 | roughness | 0.001267 | 0.001266 | 0.001266 | 0.480176 | 0.000609 |
| centered | 1/1024 | normal | 0.000944 | 0.000944 | 0.000944 | 0.569390 | 0.000160 |
| centered | 1/64 | roughness | 0.020269 | 0.020114 | 0.020114 | 0.482812 | 0.009747 |
| centered | 1/64 | normal | 0.015109 | 0.014945 | 0.014945 | 0.569390 | 0.002535 |
| centered | 1/8 | roughness | 0.162153 | 0.152196 | 0.152196 | 0.502500 | 0.077712 |
| centered | 1/8 | normal | 0.120870 | 0.110400 | 0.110232 | 0.569390 | 0.018682 |
| centered | 1/2 | roughness | 0.648610 | 0.489305 | 0.489305 | 0.570000 | 0.295436 |
| centered | 1/2 | normal | 0.483478 | 0.315968 | 0.312098 | 0.569390 | 0.063144 |

The benchmark for normals comes from the entire range of allowed slopes. The probe is a lower check copied from the original finite grid. Both path methods describe the same neural function. This retrospective calculation changes only what we can bound. It supplies no new observations of shading, no test of other materials and no evidence of a visible improvement.

## Reproduce

From the repository root run `python spill/test_chord.py`, `python spill/report_chord.py`, `python spill/audit_chord.py` and `python spill/test_chord_text.py`. Two calculations of the derivative estimates agreed exactly. The audit uses a separate corner search for clamped corrections, the dot product of opposite slopes and the original archived probes. No probe exceeded a final limit. Render the diagram with `python spill/chord_figure.py`.

The first synthetic corner test accidentally applied both signs to the right side of each inequality, leaving the lower sides unconstrained. We fixed the test before using the trained weights. Explicit zero-derivative and saturation checks, 48 clamped product cases, checks on both sides of three transitions and 625 rational slope pairs passed. These checks concern the real-arithmetic formulas.
