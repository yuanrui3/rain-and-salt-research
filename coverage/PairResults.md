# Does predicted coverage reverse the ranking on individual storms?

The [plan](PairPlan.md) compares higher and lower penalty weights. Better means smaller drift at the higher weight. Rows use reference coverage and columns use predicted coverage. Each channel includes all 164 synthetic pairs. The absolute tie tolerance is 1e−9.

## Neural material

Strict reversals on at least one channel occurred in **1 of 164 pairs**. Roughness reversed in 0, normals in 1, and both in 0.

| Channel | Reference | Better | Tie | Worse |
|---|---|---:|---:|---:|
| rough | Better | 10 | 0 | 0 |
| rough | Tie | 2 | 131 | 3 |
| rough | Worse | 0 | 0 | 18 |
| normal | Better | 8 | 0 | 0 |
| normal | Tie | 2 | 131 | 3 |
| normal | Worse | 1 | 0 | 19 |

## Analytic material

Strict reversals on at least one channel occurred in **1 of 164 pairs**. Roughness reversed in 0, normals in 1, and both in 0.

| Channel | Reference | Better | Tie | Worse |
|---|---|---:|---:|---:|
| rough | Better | 10 | 0 | 0 |
| rough | Tie | 2 | 131 | 3 |
| rough | Worse | 0 | 0 | 18 |
| normal | Better | 8 | 0 | 0 |
| normal | Tie | 2 | 131 | 3 |
| normal | Worse | 1 | 0 | 19 |

Each set of pair scores recovered its [pooled drift](Results.md). The coarse control had zero drift. These comparisons reuse previously inspected storms and cannot establish visible differences or population rates.

Run `python coverage/pair_score.py` to reproduce the tables.
