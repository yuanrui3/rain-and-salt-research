# The order flag helps the fitted forecast but misses the oracle

The [primary test](OrderPlan.md) failed. On the 121 nights where both histories yielded the same frost byte, keeping seven frost bits and one correct weather-order bit reduced mean error from 0.31953 to 0.22810. The order-blind oracle could reach 0.15136. It knew both targets when choosing its shared pair of frost values. The fitted forecast had to predict the endpoints of excluded nights.

| Replay | Eight frost bits | Seven plus order | Oracle mean interval | Better / worse / unresolved vs oracle |
|---|---:|---:|---:|---:|
| 2 s | 0.319528 | 0.228103 | 0.151354–0.151360 | 38 / 83 / 0 |
| 10 s | 0.353209 | 0.244821 | 0.181718–0.181724 | 43 / 78 / 0 |

Intervals round outward. Each night contributes the larger of the two errors in the predicted action response. The distance combines frost change and roughness change at 64 sites through the same analytic material. The counts compare individual nights, while the decision compares means.

## Does the fitted advantage depend on selecting collisions?

| Replay | Other 391, eight bits | Other 391, with order | All 512, eight bits | All 512, with order |
|---|---:|---:|---:|---:|
| 2 s | 0.512341 | 0.206526 | 0.466774 | 0.211625 |
| 10 s | 0.510376 | 0.209778 | 0.473233 | 0.218059 |

The fitted advantage was larger outside the collisions. Distinct codes permit distinct predictions, but do not guarantee accurate ones. Only the collision rows support the shared-pair oracle comparison.

The [scorer](order_score.py) checks the archived scalar errors, collision identities, lower bounds, distances and weighted means. See the [scores](order.txt) and [oracle brackets](radius.txt). Both replays use the same previously inspected synthetic training nights with four-fold cross-fitting. The flag is correct by construction. These are material errors with no measured visual threshold.
