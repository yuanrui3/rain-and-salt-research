# A perfect total can conceal a transfer between stores

The [two storms](Sensors.md) supply 12 mm each and agree at every input sensor. After one day the late storm leaves more water in soil, less in groundwater and less already released. A predictor using those sensors and the total can conserve water exactly and still have to reassign **at least 0.312913446 mm** between accounts in the worse case, rounded to nine significant digits. The bound is sharp for these two storms.

| Account | Half the late minus early difference, mm |
|---|---:|
| Soil excess X | +0.312913446 |
| Groundwater G | −0.307978983 |
| Cumulative release Q | −0.00493446300 |

Release is an accumulated outflow. Counting it here keeps exported water in the accounting identity. It is unavailable for subsequent use in these two stores.

## Calculation

Let A = 24/48, B = 24/840 and z = t/24. Define

    J(D) = ∫₀¹ exp(−D(1−z)) z²(1−z)² dz.

Half the forcing difference is the negative derivative of z²(1−z)² with respect to z. The response to an input impulse has [soil and groundwater weights](Moments.md) exp(−A(1−z)) and A/(A−B) times the difference of the B and A exponentials. The release weight is one minus their sum. Integrating each against the forcing difference by parts gives

    ΔX = 24 A J(A)
    ΔG = 24 A [B J(B) − A J(A)] / (A−B)
    ΔQ = 24 A B [J(A) − J(B)] / (A−B).

Here Δ denotes a half-difference. The boundary terms vanish. J decreases strictly. D J(D) increases on this range since its integrand has derivative proportional to 1−D(1−z) > 0. These signs establish the directions of both transfers. The three expressions add to zero exactly. The [rational check](check_allocation.py) bounds both integrals by alternating series before rounding.

## Why the midpoint is optimal

For any prediction with the same total, the amount assigned to the wrong accounts is half the sum of the three absolute errors. It counts a transfer just once. The two endpoint vectors are separated by 2ΔX in this distance. A single prediction must be at least ΔX from one endpoint by the triangle inequality. A midpoint prediction attains that error on both storms and simultaneously attains all three individual worst-case bounds in the table. The constant 0.5 mm/h input produces that midpoint by linearity, stays inside the admissible regime and matches the total exactly.

The [pre-fit check](AllocationPlan.md) concerns only the two prescribed histories. The best common estimate may have a small release error while leaving much larger uncertainty in the subsurface stores. These amounts describe ambiguity in an estimate. They do not represent physical transfers that go backward in time.
