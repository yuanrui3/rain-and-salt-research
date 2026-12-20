# Knowing the total film can still leave the local stamp uncertain

**Exact wet-area maps and the exact amount of film on each branch left two of eight mask regions ambiguous under continuous drying.** On the integer grid only one of those two ambiguities was detectable. One depth reading, sufficient under [uniform drying](ReturnResults.md), failed in six regions. A reading in each zone resolved every case.

[Design published before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/c5f7a926ce031d3f3f6645efaf31648841bacd32/contact/Zones.md) · [Exact bounds and examples](zones.txt) · [Calculation](zones.py)

The target is the stamped minus unstamped thickness at each of 221 sites. Both starting maps are known. During a four-second gap all sites on the left, including the centre line, lose u units of film. The right side loses v. Each unit is 1/256 mm. Each loss ranges from 0 to 96 and film cannot become negative. Every comparison supplies both final wet-area maps, including the unstamped counterfactual.

## How a grid hides an ambiguity

Consider 32 ≤ u < 64 and 64 ≤ v ≤ 96. The unstamped branch is dry. The stamp leaves 41 wet sites on the left and 32 on the right. Both masks remain fixed. The only changing total is the stamped one. To preserve it, a change of a units on the left and b on the right must satisfy

    41a + 32b = 0.

The smallest nonzero integer trade is 32 units against 41. Neither change fits in this rectangle. Exhaustive testing on the integer grid therefore suggests that two totals and the masks determine the answer here.

With continuous loss, take (u, v) = (32, 80) and (1824/41, 64). The left side loses 512/41 extra units at each of 41 wet sites. The right retains 16 extra units at each of 32 wet sites. The totals agree exactly, yet the signed fields differ by 0.031734 mm RMS. This example realizes half the largest continuous separation. Both examples use the same fixed surface.

In a second region the ambiguity survives discretization. Losses (64, 85) and (92, 64) give identical observations and differ by 0.047681 mm RMS in local stamp effects. This time the changes balance over 24 left sites and 32 right sites.

## All observations and controls

There were six two-dimensional regions, two one-dimensional edges and no isolated corners. Each count below gives ambiguous regions as **areas + edges**. The gap columns report the largest possible RMS separation in mm, using the supremum for continuous loss. Half that separation lower-bounds the worst-case RMS error of any one deterministic answer to the shared observation.

| Information in addition to both masks | Grid count | Continuous count | Missed by grid | Grid gap | Continuous gap |
|---|---:|---:|---:|---:|---:|
| None | 6 + 2 | 6 + 2 | 0 | 0.079265 | 0.081088 |
| Stamped total | 3 + 0 | 6 + 0 | 3 | 0.047681 | 0.063469 |
| Both totals | 1 + 0 | 2 + 0 | 1 | 0.047681 | 0.063469 |
| Depth at the deepest starting site | 6 + 0 | 6 + 0 | 0 | 0.052158 | 0.053840 |
| Depth at each zone’s deepest starting site | 0 + 0 | 0 + 0 | 0 | 0 | 0 |

The continuous gaps for masks alone and for a single depth are limits at excluded boundaries. The other extrema are attained. With both totals the continuous worst-case error is at least 0.031734 mm. Adding the unstamped total decreased the number of ambiguous regions but left the largest gap unchanged.

The single sensor at (1, 0) cm recovers the right-hand loss. A second reading at (−6, 0) cm accounts for the left. If the deepest point in a zone is dry, the entire zone is dry in both branches. This argument depends on a common loss within each zone and known starting depths.

## How the bounds were checked

Within a mask rectangle the signed stamp depth changes with loss only where exactly one branch is wet. If the two zones have e and f such sites, changing their losses by a and b gives squared RMS separation (e a² + f b²)/(221 × 256²) in mm². The slopes of a branch sum are the negatives of its wet-site counts in the two zones.

The [solver](zone_box.py) restricts loss differences to those preserving the readings. Two independent rows force zero change. With one independent row (p, q), the allowed differences are multiples of (q, −p). Divide by the greatest common divisor for the primitive integer step. A continuous change can follow the same direction even if a whole step would leave the rectangle. Without an active row, each axis is free up to the width of its interval.

The [independent replay](zone_check.py) enumerates all 9,409 integer pairs, groups them by their actual masks and readings, and checks distances using full film fields. For continuous losses it checks corners and edge intersections of the closed difference box. A boundary excluded by a mask change can give a supremum without any pair attaining it. We checked the listed examples directly against the clipped fields using rational arithmetic. All equal-loss cases matched the earlier replay.

Run `python -B contact/test_zone_box.py`, `python -B contact/test_zones.py` and `python -B contact/zones.py` from the repository root. Compare the final output with [zones.txt](zones.txt). The records give lower corners, continuous and grid spans, dimensions, numbers of sites wet in only one branch, wet counts for omission and stamp, and per-rectangle squared numerators. Bound rows give the ambiguous count, the breakdown by dimensions 0, 1 and 2, squared separation in mm², RMS separation and its half in mm, and whether the extremum is attained. Pair rows give losses and their actual squared separation. Continuous examples realize half the supremum in distance. Extra examples for ambiguities missed by the grid realize one third of the corresponding rectangle's supremum.

These are counts of distinct mask regions. They do not measure how often a weather history occurs. All sites have equal area, all readings are exact, and losses are constant within each zone. This example provides no field calibration or perceptual comparison.
