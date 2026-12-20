# Why an extra ambiguous interval need not increase worst-case error

The [coverage test](CoverResults.md) leaves one case open. Here we combine its published interval construction with the earlier [slope bound](RiskSlope.md). This is a retrospective proof for that case. All five segments were inspected before choosing this argument. The earlier tables and their decisions remain unchanged.

The question is whether an initial-minus-final reading with a possibly moving probe (Moved) has larger optimal worst-case error than a single final reading (Final) at +2 cm with zero additive error. For each instrument we allow the same shifts used in the [original design](Position.md). The prediction is an unrestricted signed roughness map.

## Which history pairs are added?

Let (a,b) be the two ordered history parameters, with 0 ≤ a ≤ b ≤ 1. Under each of the two designs an ambiguous pair gives the same reading for some choice of shifts. Each row below is a closed line segment of such pairs, specified by its two endpoints. The length b−a is affine along the segment, so the last column is its maximum at the two endpoints.

| Present in | First pair | Last pair | Largest b−a |
|---|---|---|---:|
| Both | (0, 0) | (1, 1) | 0 |
| Both | (0, 1/6) | (25/81, 1) | 56/81 |
| Moved | (0, 1/3) | (9/17, 9/17) | 1/3 |
| Moved | (0, 32/81) | (49/81, 1) | 32/81 |
| Moved | (9/17, 9/17) | (19/27, 1) | 8/27 |

The three additional segments contain no interval longer than 32/81. The uncovered interval from the original test is genuine. The next step explains why none of the added pairs can determine the worst error.

## Compare endpoint distances directly

Write M > 0 for the RMS of the per-site minimum absolute derivatives along the path, as in the [slope proof](RiskSlope.md). The roughness distance across an interval of length l is between Ml and 1.5Ml. These bounds apply to individual intervals, so we can compare different parts of the same design.

* The common pair (25/81, 1) has distance at least 56M/81.
* Every pair on an added segment has distance at most 48M/81.

Thus the maximum distance for Moved must occur on a shared segment. Final has precisely the shared segments. The [midpoint result](PositionRisk.md) gives optimum worst-case RMS error equal to half this maximum for each design. **The two errors are equal.** This proof does not identify which shared pair maximizes roughness distance.

That completes the ordering on this analytic film. Across the 312 comparisons there are 150 ties and 162 strict decisions. No claim follows about individual readings, normals, visible motion or an optimal choice of real sensor.

Run `python -B contact/test_last_interval.py` to [check the five segments](test_last_interval.py) against two independent constructions, verify their endpoint lengths and reproduce the combined totals from the earlier decisions.
