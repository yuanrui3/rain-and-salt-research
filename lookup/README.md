# A lookup table outperformed the synthetic neural ice material

**Decision.** Keep both controls for an independent test. The earlier advantage over a small quadratic does not support preferring the network over a comparably sized fitted material. A 24-knot table plus a quadratic produced lower mean error on all four outcomes across both weather groups and all three sources of state. The result is specific to a synthetic target with a dominant nonlinear ridge, which motivated the table design. The target itself can be evaluated exactly.

[Plan](Plan.md) · [Code](trial.py) · [Inputs](../SHA256SUMS) · [Complete results](results.txt)

## What changed

Both approximations use the same 24,576 input–target pairs, four anchored waves and frost input. A linear regression on the training roughness response determines the table index. Only two adjacent knots are evaluated at a point. Each knot gives a local affine prediction of the two slopes and roughness correction. A quadratic supplies the broad response. Support, clipping, normalization and surface phases match the original experiment. No rendering or data collection occurred.

The fitted table stores 894 scalars against 915 for the network. A direct evaluation of the table uses 9 projection products, 45 pairwise feature products, 162 nonconstant quadratic terms, 54 nonconstant local terms and 3 interpolation products, plus index scaling, clipping, additions and addressing. The network has 864 weight products and 48 tanh calls. Both share the input wave functions and material conversion. Array access and hardware scheduling matter. This arithmetic count gives no measured frame-time advantage.

## Effect with the same two-second reference state

Smaller errors are better. Each group contains 128 paired weather histories. Order and heater columns measure error in signed roughness differences. Each comparison uses the same 64 points per surface.

| Group | Material | Roughness | Normal angle | Order | Heater |
|---|---|---:|---:|---:|---:|
| Ordinary | Quadratic | .012660 | .40227° | .016042 | .009215 |
| Ordinary | Network | .000734 | .04847° | .000914 | .000506 |
| Ordinary | Table | .000051 | .03143° | .000070 | .000044 |
| Longer | Quadratic | .014501 | .46633° | .017455 | .006644 |
| Longer | Network | .000844 | .05644° | .001015 | .000373 |
| Longer | Table | .000059 | .03547° | .000075 | .000030 |

With reference state, all eight paired 95% intervals favored the table. For example, on ordinary nights network minus table roughness error was +.000684 with interval [+.000624, +.000744]. These intervals resample nights conditional on one training realization, four phases and an already inspected pilot. They do not quantify a visual threshold or establish an advantage on different materials.

## What happens when weather state is predicted

On ordinary nights the network’s roughness error increased by .034038 when the streaming estimate replaced reference state. Changing the renderer from network to table under that streaming estimate reduced error by only .000243. The state substitution produced a larger change than swapping these approximations on every reported endpoint in both groups. With streaming input on longer nights, the table's advantages in order and heater effects were unresolved. Their intervals covered zero. This failure to distinguish the two models matters for a claim about physical behavior.

The network and table both showed zero predicted order contrast with history-blind inputs. Full thaw and absent support removed the table residual exactly. These controls cannot establish that the predicted state will actually clear on time.

An [independent score check](TablePairAudit.md) recomputes all 24 paired differences and their interval endpoints using whole-night counts.

## Reproduction

Run from the project root. The table is fitted in memory. The script checks the stored pilot means, equivalent dense and interpolated evaluations, coordinate reordering, material limits and controls. A second run reproduced every printed value.

```sh
d=lookup
python3 reproduce.py --verify-only
python3 -B "$d/trial.py" | diff -u "$d/results.txt" -
```

Keep the new storm groups sealed. A future material comparison needs an independent appearance source with measured light or a documented camera model, a matched conventional alternative, and a separate motion check.

## Cross-platform reproduction

A second CPU platform found a maximum raw quadratic coefficient difference of 2.70 × 10⁻⁸. The original check against the frozen coefficients failed at 10⁻¹⁰. This basis contains four exact redundancies. Each wave contributes a squared sine and a squared cosine whose sum equals the intercept column. Floating-point changes can move weights between these columns.

The verifier retains the general release tolerance on the raw fit. It then folds each squared cosine into the intercept and its paired squared sine and checks **every identifiable coefficient** to absolute tolerance 10⁻¹⁰. It also compares all three unclipped predictions on each of the 24,576 training examples at the same tolerance. The prespecified checks on table interpolation, permutation, zero support, unit normals and published scores are unchanged. The stored weights and reports are unchanged.
