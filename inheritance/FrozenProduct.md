# Matching the half-hour frost update with fewer state changes

The [earlier shortcut](FrozenSkip.md) preserved thickness but changed the material. When we retained each half-hour relaxation factor in a product, all 656 history and schedule combinations matched the half-hour material within tolerance. Active state updates fell from 7,712 to 5,722. Padded updates stayed at 11,808.

## Which reference does this preserve?

The [plan](FrozenProductPlan.md) targets the discrete half-hour solver. It makes no claim of greater accuracy against a physical surface or the ten-second simulation. We keep the same 164 training pairs, two orders, two schedules and fixed coverage gates from the ten-second target. Each history has five constant intervals.

For an interval longer than half an hour, require both initial heat H and predicted heat H + aT to be strictly negative, with T measured in hours. In exact arithmetic, linear heat stays negative throughout, so neither damping nor the rime reset applies. Use ordinary half-hour stepping elsewhere, including at either zero endpoint.

Each frozen step of length h multiplies the deviation from equilibrium g by max(0, 1 − rh) for relaxation rate r. As in the [earlier relaxation analysis](../reachable/Results.md), the factors compose. For n complete half hours and a remainder u in hours, the new rime from starting value x is

    g + (x − g) max(0, 1 − r/2)^n max(0, 1 − ru).

The [implementation](frozen_product.py) counts this as one update. It still evaluates a predicate, a power and arithmetic. Neither count measures runtime, GPU work or energy.

## Numerical checks

We collapsed 958 of 3,280 intervals. The maximum absolute heat and rime discrepancies were below 1.78 × 10⁻¹⁵ mm ice equivalent and 2.23 × 10⁻¹⁶ respectively, against a tolerance of 10⁻¹⁰ for each. The coverage and frost bytes had zero disagreements each at the 2,624 intermediate endpoints and zero each at the 656 final endpoints. No final normal or roughness component differed by more than 10⁻¹² at any of the 16 sites. Each padded batch still paid for its longest lane. [Grouping by required updates](LaneWork.md) instead of duration lowered the ideal count in smaller fixed groups.

The [scalar check](test_frozen_product.py) shares the rates, reconstructs both schedules and iterates the half-hour recurrence separately per lane. It checks decisions, states, both codes and work counts, including separate synthetic tests for zero endpoints, phase changes, saturation and remainders.

**A constructed exception.** Keep heat fixed at −2, g = 0 and r = 0.5 per hour. Start rime at 0.05331282839933359 and run for one hour. Two binary64 updates give 0.02998846597462514 and frost byte 6. Multiplying once by 0.5625 gives 0.029988465974625143 and byte 7. The values straddle the rounding decision in the packing calculation. This example uses constructed coefficients outside the replay and gives no frequency estimate.
