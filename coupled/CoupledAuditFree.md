# The implication survives arbitrary surface counts

[Plan](CoupledAuditFreePlan.md) · [Certificate](coupled-audit-free.txt) · [Search](coupled_audit_free.py) · [Independent checks](test_coupled_audit_free.py)

**Whenever streaming loses the neural roughness comparison, it also loses the analytic comparison.** This holds for any assignment of the four surfaces to the 128 ordinary nights, even if all nights receive the same surface. The analytic-only [counterexample](CoupledAuditNesting.md) still rules out the converse.

Keep the ten-second reference throughout. Let A and N be the analytic and neural gaps in mean absolute error for the signed roughness change from parking to idling. Both subtract coarse error from streaming error. Each night receives the same surface for both methods, shaders, orders and actions.

## Why comparing the gaps directly misses the result

The smallest value of A − N is negative without balanced counts. That comparison asks whether A always exceeds N, even when both favor streaming. We only need to know whether A stays positive when N is positive.

For any nonnegative λ compute the least value of A − λN. With unrestricted labels, each night can choose its least costly surface independently. At λ ≈ 1.058083 the resulting minimum is approximately **+0.000009961**. The exact fraction in the certificate is positive even after allowing 10⁻¹² error in each archived score difference, which costs at most (1 + λ) × 10⁻¹². Hence N > 0 forces A > 0.

## A check that uses only two assignments

The search examined 658 candidate weights, including endpoints and within-night intersections. At the maximizing weight two assignments attain the same minimum.

| Assignment | A | N |
|---|---:|---:|
| Smaller N | −0.000017825086 | −0.000026260646 |
| Larger N | +0.000012732542 | +0.000002619539 |

Decreasing the weight reduces the first assignment's value of A − λN. Increasing it reduces the second's. Either assignment gives an upper bound on the minimum at any weight. Verifying both are optimal at their crossing therefore certifies the search result independently of the candidate list. Both assignments were also replayed through the original material functions.

This implication depends on the fixed synthetic inputs. It gives no ranking guarantee for a new weather sample, a different reference step or an untested surface.
