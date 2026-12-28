# What did the thirty lost measurements share?

[Plan](DriftOrderGatePlan.md) · [Signatures](drift-order-gate.txt) · [Replay](drift_order_gate.py) · [Independent scalar checks](test_drift_order_gate.py)

All [30 losses](DriftOrderLoss.md) on the restricted 16-bit integer grid involved just three combinations of input codes and reference gates. Only the dry-first history changed between update schedules. Its frost value moved by one byte step. The largest absolute change in either stored coordinate, before encoding, stayed below one millionth.

| Pair | Occurrences | Dry-first byte change | Largest coordinate change | At full positive coverage |
| --- | ---: | ---: | ---: | ---: |
| 5 | 11 | 1 → 0 | 2.065e-08 | 5.677e-04 |
| 55 | 15 | 1 → 2 | 7.328e-07 | 5.663e-04 |
| 55 | 4 | 2 → 1 | 7.328e-07 | 5.663e-04 |

We kept closed gates at zero and changed each strictly positive reference gate to one, holding the codes and sites fixed. Under that intervention neither the integer nor the half encoder lost any of the selected contrasts. With the original gates, the two-half format lost only the 11 occurrences from pair 5.

This intervention changes the material input itself. The test singles out known losses and cannot estimate how often the effect occurs elsewhere. Full coverage would change the weather response. It serves only to isolate the role of partial coverage.

[Can a nonlinear grid help?](DriftOrderPower.md)
