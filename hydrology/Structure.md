# What a fitted operator can learn in H1

This analysis was developed after specifying [the pilot](Plan.md) and before running either fit. It concerns the fixed basis, linear equations and manufactured inputs. It does not assume the performance of either fit.

## The two fits are algebraically related

For quadratic forcing with coefficients (a,b,c), the three sensor readings are a, (a+2b+c)/4 and c. These recover b exactly in real arithmetic. Appending an intercept gives four linearly independent training rows at 000, 100, 010 and 001. In particular the sensor matrix after subtracting the 000 row from the others has nontrivial block determinant 1/2.

For a per-history fit write the residual equations as A w ≈ y. The feature derivatives, dynamics matrix and observation times fix A for every history. The right-hand side y is affine in the forcing coefficients because it adds the same initial-state contribution each time. When A has full column rank, least squares gives a unique solution linear in y.

The operator uses the same A and an affine function of the three sensor values to supply w. Its four training rows are invertible, so each training history can attain its separate least-squares optimum simultaneously. For any new quadratic history the operator's coefficient vector is therefore

    (1−a−b−c) w₀₀₀ + a w₁₀₀ + b w₀₁₀ + c w₀₀₁.

This is exactly the individual fit on that quadratic in exact arithmetic. The coefficients need not be positive. The ordinary cases test a known affine extension on a fixed function space. They cannot establish discovery of nonlinear dynamics. Forcing outside that space is first mapped to the unique quadratic passing through the three readings. Consequently a discrepancy with the individual fit may reflect unequal information. The [audit](AuditPlan.md) checks rank and agreement before any numerical inference.

## A perfect end-of-day balance can hide an intermediate error

For [the matched pair](Sensors.md), integrate the difference between each input and the constant reconstruction of 0.5 mm/h. At normalized time z the cumulative anomaly in mm is

    ∓24 z² (1−z)².

At noon the inputs have delivered 4.5 and 7.5 mm. At midnight both have delivered 12 mm. Since X + G + Q changes by exactly the cumulative input, every common prediction has a worst-case absolute balance defect of at least **1.5 mm at noon**. This includes models with no terminal imbalance. The exact constant reconstruction attains the lower bound at noon and balances on both histories at the end. A conservation loss based only on the reconstructed forcing could show zero residual throughout.

The 0.01 mm screen applies only to the ordinary functions. The separate matched pair diagnoses missing information. Its bound cannot be lowered by adding layers to a deterministic model with these same observations.

## A continuous solution need not reproduce a discrete update

Suppose a constant 1 mm/h enters for one hour above the recharge threshold, with evaporation absent and ample capacity. Write r = exp(−1/48). Crediting the full input before exponential recharge leaves excess (X₀+1)r. Integrating the input continuously gives X₀r + 48(1−r). The continuous result is higher by 48−49r mm, about 0.01027 mm. It is positive since exp(1/48) exceeds 1+1/48. The difference concerns soil storage, not mass loss. The paired groundwater transfer must also be accounted for.

H1 compares against continuous dynamics and an explicit Euler baseline. Neither should be labelled the discrete game solver. Reproducing the actual update would require a separate matched evaluation of the stock and transfer sequence.
