# What can change without changing a single fitting label?

**We rejected invariance.** Moving cuts within gaps between fitting readings gave a pooled lower bound on mean defrost response error ranging from 0.0164534648 to 0.0171691213. The [test](SlackPlan.md) compares the exact difference, 0.000715656548, with 1e−12.

We used four folds of 512 previously examined synthetic training nights. Each fold built one table from 384 nights and excluded 128. Both weather orders, both actions and both solver steps stayed together. Within each fold, every reported placement gives the same code on every fitting reading.

## What the fitting rows determine

Across 1,024 within-step comparisons the attainable number of collisions ranged from 76 to 80. Rounding alone forced 16. At least 60 additional collisions remained with these fitting partitions. Tables fit the five-bit budget on 4 of 4 folds.

| Fold | Cuts | Grid ties | Extra at count minimum |
|---|---:|---:|---:|
| 0 | 23 | 7 | 9 |
| 1 | 24 | 4 | 14 |
| 2 | 23 | 4 | 24 |
| 3 | 24 | 1 | 13 |

## Fixed rules and sensitivity limits

Upper places each cut at its occupied upper reading. Middle uses the lower integer midpoint of its permissible range. Neither rule sees excluded readings when placing cuts. The four extrema deliberately use the excluded data. Count minimizes or maximizes collisions. Cost minimizes or maximizes the defrost bound. These limits quantify ambiguity. They are unsuitable as estimates of predictive skill.

Changes counts individual histories with unequal labels across solver steps. Pairs counts opposite orders receiving identical codes. On a collision the [bound](README.md) charges half the absolute difference in responses to idling with automatic defrost versus parking. All other comparisons contribute zero. Each step divides by all 128 excluded nights per fold or 512 pooled. The joint bound averages the two step means using a common table per fold.

| Fold | Rule | Changes | 2 s pairs | 2 s bound | 10 s pairs | 10 s bound | Pairs | Mean bound |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| All | upper | 24 | 38 | 0.0164313173 | 38 | 0.0164756123 | 76 | 0.0164534648 |
| All | middle | 19 | 39 | 0.0168474203 | 39 | 0.0170181923 | 78 | 0.0169328063 |
| All | count min | 20 | 38 | 0.0164313173 | 38 | 0.0164756123 | 76 | 0.0164534648 |
| All | count max | 20 | 40 | 0.017058041 | 40 | 0.0172802017 | 80 | 0.0171691213 |
| All | cost min | 20 | 38 | 0.0164313173 | 38 | 0.0164756123 | 76 | 0.0164534648 |
| All | cost max | 20 | 40 | 0.017058041 | 40 | 0.0172802017 | 80 | 0.0171691213 |
| 0 | upper | 4 | 8 | 0.0148203061 | 8 | 0.0146480455 | 16 | 0.0147341758 |
| 0 | middle | 2 | 8 | 0.0148203061 | 8 | 0.0146480455 | 16 | 0.0147341758 |
| 0 | count min | 3 | 8 | 0.0148203061 | 8 | 0.0146480455 | 16 | 0.0147341758 |
| 0 | count max | 3 | 8 | 0.0148203061 | 8 | 0.0146480455 | 16 | 0.0147341758 |
| 0 | cost min | 3 | 8 | 0.0148203061 | 8 | 0.0146480455 | 16 | 0.0147341758 |
| 0 | cost max | 3 | 8 | 0.0148203061 | 8 | 0.0146480455 | 16 | 0.0147341758 |
| 1 | upper | 9 | 9 | 0.00742298427 | 9 | 0.0073208827 | 18 | 0.00737193349 |
| 1 | middle | 9 | 10 | 0.00908739621 | 10 | 0.00949120306 | 20 | 0.00928929963 |
| 1 | count min | 9 | 9 | 0.00742298427 | 9 | 0.0073208827 | 18 | 0.00737193349 |
| 1 | count max | 9 | 11 | 0.00992987902 | 11 | 0.0105392403 | 22 | 0.0102345597 |
| 1 | cost min | 9 | 9 | 0.00742298427 | 9 | 0.0073208827 | 18 | 0.00737193349 |
| 1 | cost max | 9 | 11 | 0.00992987902 | 11 | 0.0105392403 | 22 | 0.0102345597 |
| 2 | upper | 3 | 14 | 0.0304319369 | 14 | 0.0310343498 | 28 | 0.0307331434 |
| 2 | middle | 4 | 14 | 0.0304319369 | 14 | 0.0310343498 | 28 | 0.0307331434 |
| 2 | count min | 3 | 14 | 0.0304319369 | 14 | 0.0310343498 | 28 | 0.0307331434 |
| 2 | count max | 3 | 14 | 0.0304319369 | 14 | 0.0310343498 | 28 | 0.0307331434 |
| 2 | cost min | 3 | 14 | 0.0304319369 | 14 | 0.0310343498 | 28 | 0.0307331434 |
| 2 | cost max | 3 | 14 | 0.0304319369 | 14 | 0.0310343498 | 28 | 0.0307331434 |
| 3 | upper | 8 | 7 | 0.0130500421 | 7 | 0.012899171 | 14 | 0.0129746066 |
| 3 | middle | 4 | 7 | 0.0130500421 | 7 | 0.012899171 | 14 | 0.0129746066 |
| 3 | count min | 5 | 7 | 0.0130500421 | 7 | 0.012899171 | 14 | 0.0129746066 |
| 3 | count max | 5 | 7 | 0.0130500421 | 7 | 0.012899171 | 14 | 0.0129746066 |
| 3 | cost min | 5 | 7 | 0.0130500421 | 7 | 0.012899171 | 14 | 0.0129746066 |
| 3 | cost max | 5 | 7 | 0.0130500421 | 7 | 0.012899171 | 14 | 0.0129746066 |

The [archive](slack.txt) includes exact fractions and integer cuts for each witness. Two dynamic programs checked the extrema and direct replay checked all reported placements. The ranges condition on the chosen fitting labels. A different partition can give different limits.

Run `python -B memory/slack_score.py` and `python -B memory/test_slack_report.py`.
