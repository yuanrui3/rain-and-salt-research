# When keeping only the change loses information

**Keeping both depths reduced ambiguity at all 13 probe positions compared with keeping only their difference.** This held at the primary error setting. Compared with a single final reading, saving the difference helped at five positions, tied at one and hurt at seven.

[Protocol published before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/e442446543c650a04ce966528cb306c5932f9c83/contact/Position.md) · [All 260 cases with witnesses](position.txt) · [Why the drying history matters for roughness](SharedDepth.md)

We reused a synthetic film after a stamp. By twelve seconds the same total water had disappeared in every history. The history parameter t runs from 0 (all drying on the right) to 1 (all drying on the left). Changing t changes the stamp's effect on roughness even though the effect on thickness stays the same. A probe averages nine sites and can be one centimetre to either side of its nominal position. Each depth reading can err by up to 1/256 mm in the primary comparison.

![The difference helps on the left and hurts on the right. Keeping both readings gives a shorter bar than the difference at every position.](position.svg)

Each bar shows D, the largest distance between two values of t that could produce the same report. Zero means the history is identified. One means the two opposite drying histories can be indistinguishable. The smallest achievable worst-case absolute error in t is D/2. This is an error in the allocation of drying. It does not measure visible shading error.

## Why the answer changes across the film

Use units of 1/256 mm below. Both examples use a stationary probe and allow errors of one unit in each reading.

* **At −6 cm**, two possible patch centres start at 32 and 352/9. The first with t = 0 ends at 32. The second with t = 1 ends at 280/9. Either can report 31, so final depth alone leaves D = 1. All candidate patches lose 8t. Subtracting the readings cancels the starting depth, but each difference can err by two units. Two histories can therefore differ by 4/8 = 1/2. Keeping both readings distinguishes the three starting depths and reduces D to 1/4.
* **At +4 cm**, the three starting depths are separated by at least 128/9. Each patch can lose up to nine units. Even with errors, the three final ranges are disjoint because 128/9 exceeds 9 + 2. The final reading already identifies the patch, giving D = 2/9. Subtraction doubles this to 4/9. Keeping both readings retains 2/9.

These examples explain the reversal. A difference can cancel uncertainty about the starting depth. It can also discard a clue about position and combine two measurement errors. If the probe moves between readings, the starting depths need not cancel.

## All precision settings

Each cell counts **smaller / equal / larger** diameters for the first report relative to the second. Final retains the last depth. Change retains only the initial depth minus the final depth, and Levels retains both depths. These three allow a fixed unknown shift. Moved retains the difference with separately unknown shifts. Located reads the final depth at the nominal position. The error bound e applies to each depth in units of 1/256 mm.

| First versus second | e = 0 | e = 1/4 | e = 1 | e = 4 |
|---|---|---|---|---|
| Change versus Final | 7 / 4 / 2 | 7 / 0 / 6 | 5 / 1 / 7 | 0 / 13 / 0 |
| Levels versus Change | 4 / 9 / 0 | 13 / 0 / 0 | 13 / 0 / 0 | 4 / 9 / 0 |
| Levels versus Final | 7 / 6 / 0 | 7 / 6 / 0 | 7 / 6 / 0 | 4 / 9 / 0 |
| Moved versus Change | 0 / 6 / 7 | 0 / 6 / 7 | 0 / 8 / 5 | 0 / 13 / 0 |
| Moved versus Final | 0 / 11 / 2 | 0 / 0 / 13 | 0 / 6 / 7 | 0 / 13 / 0 |
| Located versus Final | 7 / 6 / 0 | 8 / 5 / 0 | 8 / 5 / 0 | 5 / 8 / 0 |

At zero error the two levels identify t everywhere. Even then the difference alone can hide a separation of 9/10 at 0 and +1 cm. At e = 4 the Final, Change and Moved reports all allow D = 1 everywhere. Levels still reduces D to 8/9 at +3 through +6 cm. The weak advantage of retaining the levels follows from having the information needed to form either simpler report. The counts show when that advantage is strict.

These positions are design choices on one constructed surface. They are neither independent samples nor a probability distribution over real placements. The errors are bounded for this sensitivity analysis. We have no instrument calibration or measured drying sequence here.

The [follow-up derivation](PositionRisk.md) asks which comparisons survive when we measure error in the roughness field itself.

## Reproduction

From the repository root run `python -B contact/position.py` and compare with [position.txt](position.txt). Each case gives e, nominal centre, report type, D, two shifts for the first history, two for the second, t, u and the common reported value or values. For a single reading we repeat the final shift. The last 24 rows give comparison counts.

Run `python -B contact/check_position.py` to [rebuild all patch averages](check_position.py) from the event replay, independently eliminate one history variable and verify every witness. The [calculation](position.py) uses exact rational vertices. The [independent method](position_elimination.py) bounds the difference directly. Run `python -B contact/test_position_bounds.py` and `python -B contact/test_position_reversal.py` for invented controls. Regenerate the chart with `python -B contact/plot_position.py` and check it and the reported comparisons with `python -B contact/test_position_report.py`.
