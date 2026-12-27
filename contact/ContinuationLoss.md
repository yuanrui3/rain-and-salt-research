# Continuing the walk with the same six sites

After the [two downward moves](ChangingLoss.md), a further **two downward moves** suffice on surface 100. For one route that works across all four known surfaces, continue downward for six more moves. In each case the all-down route is the only shortest continuation.

Keep sites 0, 1, 4, 7, 11 and 13. Start at offset zero and visit −1 and −2. At most one known location may be lost at each visit. No choice of motion may depend on the readings. The motion lasts at most 16 ticks including the two already taken.

| Surface | Extra ticks | Shortest continuations | Total offsets visited | Span guaranteeing recovery |
|---|---:|---:|---|---:|
| 100 | 2 | 1 | -4 to 0 | 4 |
| 101 | 6 | 1 | -8 to 0 | 8 |
| 102 | 6 | 1 | -8 to 0 | 8 |
| 103 | 4 | 1 | -6 to 0 | 7 |
| All | 6 | 1 | -8 to 0 | 8 |

The last column asks about **every** continuation of the fixed prefix reaching at least the stated span. Span is the largest visited offset minus the smallest. On phase 103 a particular path of span six works, while a different continuation reaching span six can still fail. The final row requires success on each phase with its identity known.

The [plan](ContinuationPlan.md) keeps the same synthetic materials and the 33 possible past shifts. The [search](continuation_loss.py) counts walks by current position and extreme offsets. A pair of shifts remains ambiguous if at every visited offset a deletion can hide the difference. The [check](test_continuation_loss.py) projects each possible deletion directly and intersects ambiguous pairs over the interval. It also constructs shortest routes by visiting any required new extremes in each possible order. No shortest route can spend a tick waiting.

Run `python -B contact/test_continuation_loss.py`. The moves change both depths by the same amount under a stipulated rule. Camera motion alone cannot be assumed to produce these readings.
