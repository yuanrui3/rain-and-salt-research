# When both state variables improve, can a blend get worse?

**Yes, even before the shader.** In seven of the 32 [alternative training splits](../fold-choice/Results.md), increasing the interaction penalty reduced drift in both thickness and rime. In four of those seven a positive weighted average of the two had *more* drift. An increase therefore need not originate in quantization, a learned network or a nonlinear response.

The quantity that changes is the wet-first minus dry-first contrast when an intermediate update moves from early to late. This test treats thickness divided by 1.6 mm and the rime fraction as two coordinates. The scale comes from the [material conversion](../penalties/Path.md). We retain the full thickness ratio without saturation. The weight t on rime gives an output of (1 − t) times scaled thickness plus t times rime. These are diagnostic measurements of state. The actual material uses different operations.

## Why separate checks can miss a reversal

Let X and Y be the two signed drifts for one storm. Squaring the blended drift introduces a term proportional to XY. The two drifts can cancel more strongly under one fit. Compare the higher weight with the lower by subtracting their means of X², XY and Y², respectively. Call the differences a, b and c. The difference in mean squared drift is

    q(t) = (1 − t)² a + 2t(1 − t) b + t² c.

Its sign also orders RMS drift. For assignment 7 both diagonal changes were negative, about −65.65 and −46.02 in billionths. The change in the mean product was +125.34 billionths. The equal blend therefore increased mean squared drift by 34.75 billionths. This is an empirical second moment about zero. Subtracting a mean drift before forming products would answer another question.

## How much follows from the component results?

The original assignment reduced drift in thickness but increased it in rime and in the equal blend. Counts below cover only the 32 alternative assignments. They reuse all 164 previously inspected synthetic storm pairs.

| Measurement | Lower drift | Equal | Higher drift |
|---|---:|---:|---:|
| Scaled thickness | 32 | 0 | 0 |
| Equal blend | 5 | 0 | 27 |
| Rime | 7 | 0 | 25 |

In assignments 5, 19 and 31 every nonconstant affine measurement improved, even allowing negative slopes. For each, the symmetric matrix with diagonal a, c and off-diagonal b was negative definite. The remaining 29 alternative assignments and the original had both improving and worsening directions even with nonnegative slopes. After the classification we found simple examples for the four cases with both diagonals negative and a reversal. Weights of 1/3 on rime suffice for assignments 3 and 26, and 1/2 for 7 and 22. The [certificate](certificate.py) tests these examples directly.

Across all 33 assignments, strict improvement held from pure thickness through t = 0.11232474. Assignment 15 reached equality first, before t = 0.11232475. This interval depends on the chosen units and fitted outputs. It gives no physical threshold for frost formation. Individual curves can recover after a reversal.

## Verification and scope

The [plan](Plan.md) fixes the new measurements. The [calculation](measure.py) treats binary output states as exact numbers after fitting and clipping. It recovers the three entries of each matrix from direct projections as well as from the component products. We checked all original thickness scores and both original rime scores. The [table](scores.txt) ends with exact rational bounds on the first loss.

A separate check allows each displayed matrix entry to move by 6 × 10⁻¹⁹ to cover printing. For an interval [0,h], set u = t/h. Then q(t) is a weighted sum of a, (1 − h)a + hb and q(h) with weights (1 − u)², 2u(1 − u) and u². The weights are nonnegative and sum to one. All three coefficients stayed negative through the lower bound for assignment 15 and through the upper bound for the others. The value at the upper bound for assignment 15 stayed positive. This verifies the bracket without the root search. The rounding allowance does not cover new model fits or uncertainty in a physical process.

Run `python -B state-metric/forms.py`, `python -B state-metric/certificate.py` `python -B state-metric/replay.py` and `python -B state-metric/test_report.py` from the repository root. Replay permits 10⁻¹² absolute variation in each displayed entry across solvers and requires the same signs, counts, limiting assignment and decimal interval. No accuracy, visibility or new-weather performance is implied. The algebra is elementary. The empirical question is whether both kinds of ordering occur in these fixed comparisons.
