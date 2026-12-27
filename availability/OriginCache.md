# Both actions can use the same wrong forecast

Two action branches can agree perfectly and still use weather that was unavailable at prediction time. In this [constructed archive](OriginPlan.md), one history has requests at ticks 2 and 4 for the same target at tick 6. The earlier request needs record 2. The later request needs record 0, issued at tick 3 and available at tick 4. The additional history needs record 1.

We asked for the most recently issued eligible forecast covering exactly that target. Reusing record 2 at tick 4 gives an eligible but stale forecast under this rule. Reusing record 0 at tick 2 reveals future information. These are different errors.

## All 720 orders of the six requests

Every key includes history and target. Each column counts orders with at least one instance of the indicated condition. Columns can overlap.

| Additional key fields | Wrong record | Unavailable | Stale | Actions disagree | Actions agree on a wrong record |
|---|---:|---:|---:|---:|---:|
| Neither | 720 | 360 | 360 | 0 | 720 |
| Action branch | 720 | 540 | 540 | 360 | 360 |
| Prediction origin | 0 | 0 | 0 | 0 | 0 |
| Both | 0 | 0 | 0 | 0 | 0 |

Without either field the first request for the repeated history determines the answer for both origins. With branch alone each action separately encounters either origin first. The four combinations of first origins occur equally often by symmetry. Three contain a later origin first on at least one branch, giving 540 orders with unavailable evidence. Two combinations give opposite choices, so the actions disagree in 360 orders.

In this immutable archive, recording the prediction origin sufficed. Real archives can also change version, site, forecast horizon or revision policy. The enumeration makes no claim about deployed code. The original six-request failure motivated the test and was known before enumeration.

Run `python -B availability/test_origin_cache.py` and `python -B availability/origin_cache.py`. The [results](origin_cache.txt) use zero-based stable record IDs and a fresh cache for each order. The tests check all 120 archive permutations, delayed availability, ambiguity, absence and a shared event family across partitions.
