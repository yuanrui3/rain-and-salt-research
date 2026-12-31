# A saved physical state can reveal past readings

For the [six-reading global cubic example](Clock.md), a general restart rule can meet the same sharp error limits as an uninterrupted calculation **if the saved quantities are exact**. This checks a boundary of the [seven-reading result](Restart.md). The restriction that the continuation add a response determined only by the new inputs matters.

Suppose the initial state is fixed and known. Store the estimates of soil excess, groundwater and cumulative release at noon. The noon reading itself is available again in the second half. Let M be the first three columns of the four-reading noon integration matrix. They correspond to hours 0, 4 and 8. Let b be its remaining column. Subtract the known initial response and b times the noon reading from the saved vector. The result is exactly

    M times (reading at 0, reading at 4, reading at 8)ᵀ.

This equality holds even for noisy reports. The [cofactor calculation](check_memory.py) puts det M strictly between −0.000933644 and −0.000933643 cubic hours. Thus the three early readings can be recovered. Feeding them to the original midnight formulas reproduces those estimates exactly, including their worst-case protection. The continuation uses the saved state to reconstruct the past instead of simply propagating its physical effect. No hidden digits were appended to a stock. This proves six readings suffice if that use is allowed. The six-reading lower bound still applies.

## Precision can dominate the calculation

[Interval checks](MemoryPlan.md) use the unrounded integration weights. A maximum absolute perturbation of one mm per saved component has an induced maximum rate error between 2875.35 and 2875.36 mm/h under this inverse. The following table accounts for cancellation in the final readout by multiplying the midnight weights by the inverse **before** taking absolute row sums.

| Output | Worst-case error amplification from a perturbed noon state, mm per mm |
|---|---:|
| Soil | 7472.37 |
| Groundwater | 3404.69 |
| Cumulative release | 44.95 |

For example, independently bounded perturbations of just 0.001 mm to each saved value can produce about **7.47 mm** of soil error in this unconstrained linear implementation. For a given output the extremum uses the signs of that row, with all remaining inputs fixed. The perturbation may yield an implausible reconstructed forcing. There is no clipping or feasibility projection. In contrast, the direct half-day physical propagation transmits only exp(−1/4) times the starting soil error to the next soil value, holding other inputs fixed.

The table measures a particular continuation. It does not prove that every six-reading algorithm is unstable or that any deployed save loses this precision. Dropping the cumulative release field, changing the initial state without retaining it or replacing the original noon report can invalidate the inverse. If the afternoon is allowed an independent cubic, the [indistinguishable pair](Restart.md) remains indistinguishable even with perfect access to the past.

## A more stable continuation for soil

The large gain above can be avoided for soil. Among affine continuations from these saved estimates and the three afternoon readings, the **smallest soil gain is about 0.78101341**, even with exact cubic recovery and nonnegative sample weights required. This construction still uses six readings. It changes the continuation rule.

Use z = (t−12)/12 and g = z(1−z)(2z−1). Let m be the three-component noon forcing response to g and d the final soil response to g over the whole day. Since g vanishes at all three afternoon readings, any exact affine soil rule with coefficients w on the saved state needs w·m = d. This identity also follows by subtracting two small admissible perturbations about the constant history. All components of m are nonnegative since g is nonnegative in the morning. Their sum is 24 in hours, and the soil entry exceeds 12. Therefore the sum of absolute coefficients is at least d/mₓ.

Set w = (d/mₓ,0,0). Subtract the known initial response from the saved soil before applying this gain. For the direct afternoon coefficients take the whole-day soil response to each quadratic cardinal polynomial of z at 0, 1/2 and 1, minus the chosen gain times its morning soil response. Add the known whole-day initial response. The three direct coefficients in hours are approximately 1.480349, 7.145427 and 1.968294. The rule integrates the quadratic basis and g exactly, hence all cubics. All effective reading weights are nonnegative, so the sharp input error limit still holds. The [rational calculation](check_memory.py) verifies these signs and the gain. With 0.001 mm saved-state perturbations this soil rule adds at most 0.000782 mm error. This is a separate result for soil alone. It does not repair the other two inverse readouts or impose the additive physical restart rule.
