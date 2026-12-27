# Fifteen adaptive depth queries versus 256 fixed ones

A diagnostic can recover the exact response of one byte-valued site with **at most 15 queries** if it can choose each starting depth after seeing earlier outputs. Any fixed set that works for every history needs all 256 depths. This assumes noiseless integer responses to repeated queries on a fixed [wash history](MixedWash.md). The [dry stamp example](WashAlias.md) illustrates why evaluating only the current state can miss an error.

## Why a fixed grid cannot omit one point

If input i is missing, compare the two functions that step from zero to one at i and at i+1. They differ only at i. At the ends use the constant one or zero for a step outside the interior. All these functions are reachable by clipped shifts. For example, a step at 17 and a step at 18 agree throughout 0–16 and differ at 17. This applies even to a fixed grid chosen with full knowledge of the response class.

## How to choose the next query

1. Evaluate 0 and 255. The lower output is the floor and their difference counts the jumps. Stop for a constant.
2. Find the first input t above the floor by binary search, at most eight more calls. Stop for one jump.
3. For two or more jumps, list admissible strides in increasing order. Each is a product of twos and threes, with at most 27 possibilities including one. For a candidate p, the response at t+p is at least the floor plus two exactly when the true stride is at most p. Bisect the list using this predicate, taking at most five further calls. The list excludes strides whose final jump would fall outside the domain.

The resulting floor, count, first jump and stride determine the full function. The bound adds two, eight and five. It does not establish optimality among adaptive strategies.

## Checks

The [implementation](wash_probe.py) checked 15,209 literal functions at caps 3–16. At byte cap it tested every admissible first jump, stride and jump count with the extreme output floors, counting a coincident pair of extremes once. It also tested all constants. Every descriptor matched and no actual query repeated.

| Jump count | Byte-cap cases | Minimum calls | Maximum calls |
|---|---:|---:|---:|
| Zero | 256 | 2 | 2 |
| One | 510 | 9 | 10 |
| Multiple | 185,927 | 9 | 15 |

A two-jump ramp stepping at 7 and 8 used all 15 calls. See the [protocol](WashProbePlan.md) and [full query transcript](wash-probe.txt). The experiment does not infer depths from images, recover the original event sequence or establish practical speed.
