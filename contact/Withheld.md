# Perfect excluded-light predictions can preserve the wrong normal

In the [timing example](Sweep.md) a flat surface brightens as each lamp fires. Hide any one reading. Using the other three, the diffuse model predicts the hidden reading **exactly in all four folds**. Yet every prediction misses the simultaneous target of 32. The entire sequence is consistent with a fictitious stationary, tilted surface.

This happens because each opposite pair sums to the same number. With the readings 25, 31, 27, 29, hiding 31 leaves 27 + 29 − 25 = 31. No hidden intensity enters the prediction. Correct prediction under a fixed acquisition order does not establish a correct normal. A future capture should independently verify synchronization or vary light order across repeats while controlling the physical state.

[Protocol](Prediction.md) · [Predictor](missing.py) · [Checks](test_missing.py) · [Report](missing.txt)

## Exact range under uncertainty

Relabel the axes so the missing intensity is k(4+3q) and its opposite k(4−3q) lies in [c,d]. Reverse the slope sign and bounds if necessary. Let q lie in [s,t]. The [complete opposing pair](Opposed.md) restricts k to an interval. Intersect it with [c/(4−3s), d/(4−3t)]. An empty intersection rejects the three measurements alone.

At each remaining k the unknown intensity lies in both [8k−d,8k−c] and [k(4+3s),k(4+3t)]. Their intersection is nonempty. Both endpoints increase with k. Evaluate the lower endpoint at the smallest feasible k and the upper endpoint at the largest. All intermediate responses occur because the feasible set is convex in (k,kp,kq) and the response is linear in those coordinates.

## Verification

| Slope domain | Feasible | Infeasible | Singleton among feasible | Largest width |
|---|---:|---:|---:|---:|
| Full square | 456 | 44 | 88 | 11/2 |
| Flat | 164 | 336 | 156 | 2 |
| Restricted signs | 268 | 232 | 112 | 5 |

Exact vertex enumeration agreed in all 1,500 cases. We then compared each prediction with five possible target intervals. Overlap agreed with four-light feasibility in all 7,500 comparisons. Target intervals entered this check only after prediction. The predictor rejects delivery of an extra observation.

Run `python contact/test_missing.py`. These are synthetic consistency checks. The set of feasible predictions is conditional on the model and input bounds. Width is not probability, and the four exclusions are dependent. No real lamp, material or trained model was evaluated.
