# When a third score counts the first two errors again

Suppose two predictors estimate how prior weather changes the effect of retaining meltwater. We score the interaction in log mass per area and log thickness. What happens if we also score log bulk density computed from the same two measurements?

In the [fixed synthetic check](Derived.md), a candidate with **32/13 times the squared error** on the two measured channels won once derived density received equal weight. With positive values and common support, a bulk density computed this way brings a preference for a particular combination of errors. It contributes no independent observation.

## One reversal

For each log₂ quantity we take the difference between the retained and drained branches under the first history, then subtract the corresponding difference under the second history. Let m and h be prediction errors in these interactions for mass per area and height. The density interaction error is m − h. Errors below are in units of 1/16 log₂ and losses in squared units.

| Candidate | m | h | Density error | Two-channel loss | Three-channel loss |
|---|---:|---:|---:|---:|---:|
| Equal errors | −4 | −4 | 0 | 32 | 32 |
| Opposite errors | −3 | 2 | −5 | 13 | 38 |

The first candidate's errors cancel in density. The second is closer in **both** measured channels, yet the extra 25 units of density loss reverse the decision.

## All comparisons

Each of the 81 error pairs on the specified grid was constructed by perturbing only the first branch. We checked the interaction directly from the logs and as the log of the ratio of two products. Comparing each unordered pair once gave the following [counts](derived.txt).

| Result | Pairs |
|---|---:|
| Strict agreement | 2,496 |
| Strict reversal | 384 |
| Tie on measured channels only | 112 |
| Tie after adding density only | 144 |
| Tie under both | 104 |
| Total | 3,240 |

The example above is the first maximum in the specified ordering. The grid gives each error pattern one place, regardless of its likelihood in any real instrument. These counts do not estimate a reversal rate in the game.

## What weighting changes

Adding density changes the loss from m² + h² to m² + h² + (m − h)². In orthonormal coordinates u = (m + h)/√2 and v = (m − h)/√2, the new loss is u² + 3v². It preserves the weight along the equal-error axis and triples it along the opposite-error axis. A strict reversal therefore requires a ratio below three between the larger and smaller original losses. This bound is sharp in continuous space. Choose a candidate along the equal-error axis with squared length just below three and another along the opposite-error axis with squared length one.

For an uncertainty check, let J have rows (1,0), (0,1), (1,−1). Independent unit-variance errors in the first two interaction estimates give covariance C = J Jᵀ for the triple. For compatible errors z = J e, the quadratic form zᵀ C⁺ z equals eᵀ e because J has full column rank. Here C⁺ is the Moore–Penrose inverse. First check compatibility. A pseudoinverse alone ignores the component outside the column space.

Run `python interaction/derived.py`. The grouped score count agreed with direct enumeration. A singular value decomposition verified the identity and all 81 losses to absolute tolerance 1e−10. All 81 injected discrepancies in the third channel were rejected.

Report channel errors separately. If preserving a derived quantity is a goal, specify its weight explicitly. If the purpose is to score independent information, track which measurements produced each label. A separate density sensor, mass from another plate or a nonpositive height requires a different model. Nothing here changes the reported storm comparisons.
