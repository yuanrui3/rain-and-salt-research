# A fresh light every night still changes which material wins

**Across a full 512-night assignment, the probability of at least one strict reversal among 12 table versus neural material rankings is at least 15.18%** under the specified independent lighting design. This exceeds the 5% tolerance. The exact probability for the full experiment is unknown. The bound does not give a failure rate per night.

![Exact probabilities for global and per-fold choices are 43.75% and 72.47%. The nightly lower bound is 15.18% and the upper bound is 100%.](risk.svg)

[Fixed calculation](Plan.md) · [All 72 individual bounds and six family results](results.txt) · [Earlier upper bounds and enumerations](../sampling/README.md)

## What changed?

Only the choice of light. For each night, draw uniformly from eight in-plane lights and independently from four off-plane lights. Use the selected directions for all sites, methods, branches and references in the corresponding light group. Compare the sign of each sampled error difference with its sign when averaging over all directions in that group. A strict reversal requires the new winner to lead by more than 10⁻¹⁰.

The earlier upper bound of 1 left open whether reversals could be rare. We now use the first six moments of the assignment distribution. For each ranking, the [fixed polynomial](Plan.md) takes positive values only on strict reversals. Its first two moments yield a lower bound by Cauchy–Schwarz. A zero lower bound is uninformative by itself.

| Draws per light group | Material lower bound | Material probability by enumeration | Forecast lower bound |
|---|---:|---:|---:|
| 1 across study | 39.12% | 14 / 32 | 0 |
| 4 across folds | 23.93% | 759,852 / 1,048,576 | 0 |
| 512 across nights | 15.18% | Unknown | 0 |

Lower percentages are rounded down. The first two rows show how loose the bounds can be. They cannot establish that drawing more often reduces risk. For the 12 forecast comparisons, [separate upper bounds](../sampling/results.txt) rule out failures for the first two rows and put nightly failure below 10⁻⁹⁹.

## Where the nightly limit comes from

The largest in-plane bound was 0.0683055 with two-second replay and a forecast without the arrival frost reading. The largest off-plane bound was 0.0896785 with ten-second replay and a forecast with the reading. The first full comparison favored the table and the second favored the network. Both used **forecast states**. For replay states the earlier [scope calculation](../display/Scope.md) found no possible reversal with one direction per night.

Within a group, taking the largest individual lower bound allows for complete overlap among the six reversal events. The groups draw independently, so the combined lower bound is one minus the product of their two complementary bounds. Using unrounded inputs gives 0.1518585 to seven decimal places.

What if the two light groups share randomness? As long as each group retains its full assignment distribution, a reversal in either group still counts. The larger individual bound alone gives **at least 8.96%** for the family, rounded down. This also exceeds 5%. The product calculation above requires independence between groups. Uniform probabilities for individual nights alone do not preserve the within-group distribution. For example, drawing one uniform light for the entire study gives those same one-night probabilities but corresponds to the first row of the table.

This is a retrospective sensitivity check on fixed synthetic responses. It measures sign stability under a prescribed choice of directions. It cannot establish the size of a perceptible difference, the frequency of illumination in a game, a speedup or how either method would rank on natural ice.

## Reproduction

From the repository root run the following in the [documented environment](../README.md).

```sh
python -B moments/witness.py
python -B moments/test_kernel.py
python -B moments/measure.py
python -B moments/verify_moments.py
python -B moments/test_coupling.py
python -B moments/figure.py
```

[The primary calculation](measure.py) adds moments by [binomial expansion](kernel.py). Each result row gives the original signed gap, assignment standard deviation, six moments after orientation and standardization, the two polynomial expectations and the strict reversal lower bound. [The independent check](verify_moments.py) reconstructs angular shading, uses cumulants and checks exact events by exhaustive enumeration for the smaller designs. The [toy checks](test_kernel.py) include overlapping events, a threshold tie, asymmetric inputs and zero variance. Calculations on study data use floating point without interval certification.
