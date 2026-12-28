# How much normalization error can this comparison tolerate?

[Plan](DriftOrderErrorPlan.md) · [Coefficients](drift-order-error.txt) · [Calculation](drift_order_error.py) · [Independent check](test_drift_order_error.py)

The [normalized result](DriftOrderUnit.md) used ideal unit vectors. What if the computed vector differs from the ideal one by at most ε in Euclidean length? Keep the error consistent whenever a key repeats at a site. We allow every previously tested table of adjacent half values and exact arithmetic for subsequent scoring.

| Final vector error | Largest certified dyadic ε | 2⁻²² | 2⁻¹⁴ | 2⁻¹¹ | 2⁻⁸ |
| --- | ---: | --- | --- | --- | --- |
| Any direction | 2⁻¹⁷ | Pass | Open | Open | Open |
| Parallel to the unit vector | 2⁻¹⁵ | Pass | Open | Open | Open |

Pass guarantees a positive pooled squared drift difference. Open means this bound is inconclusive. The parallel case covers a multiplicative scale error alone. Component rounding can also change direction. These are sufficient budgets for this synthetic comparison, with no assumption about the actual accuracy of a GPU operation.

## Derivation

At each site write the signed sum of squared contrasts as Σᵢⱼ Hᵢⱼ uᵢ·uⱼ for exact unit normals u. Expanding the perturbed expression bounds its absolute change by

    2 ε Σᵢ ‖Σⱼ Hᵢⱼ uⱼ‖ + ε² Σᵢⱼ |Hᵢⱼ|.

For the first term, center each key at the nearest-even triple after normalization and component flooring on a 2⁻⁴⁸ grid. Add the largest distance to a floored candidate plus two grid units for vector flooring. The triangle inequality bounds each row norm by the center row norm plus the sum of radii weighted by absolute coefficients. Round distances upward.

For a parallel perturbation the linear term needs only the absolute dot product of the row with its own normal. Every row sum is zero, so substitute −‖uᵢ − uⱼ‖²/2 for each dot product. For distinct keys, a rounded-up distance in grid units has a lower bound after subtracting five and clipping at zero, and an upper bound after adding four. This includes flooring both vectors and rounding the distance. Take the extremes over the allowed triples and use the exact zero diagonal distance.

Sum the coefficients over sites and compare against the certified lower margin before averaging. The independent check reconstructs the signed matrix from the schedule cells, recomputes the coefficients with 80-digit decimal arithmetic and tests both error classes by applying explicit signed perturbations.

[Explicit arithmetic paths](DriftOrderArithmetic.md)
