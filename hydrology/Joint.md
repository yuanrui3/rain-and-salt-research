# Conserving water after a save

Saving a quantity as cumulative drainage has a consequence. If an extra millimetre is added to that number, a restart should not send part of it back into groundwater. Conserving the total by itself permits precisely this. In a linear two-store example, these requirements have different precision costs.

| Requirements on the saved-state response | Smallest worst component gain, mm per mm |
|---|---:|
| Preserve the total | 1.00000000 |
| Also retain cumulative release in full | 1.01689014 |
| Also forbid groundwater perturbations reaching soil | 1.19673484 |

Each row is cumulative in its requirements. The [question and assumptions](JointPlan.md) concern affine estimators on **one global cubic**. The last restriction is exploratory. The gains measure additional errors with the input readings held fixed. A gain of 1.19673484 means that errors of at most 0.001 mm in each of three saved quantities can produce about 0.001197 mm error in the worst terminal component. The construction still protects against separate errors in the readings.

## What is conserved?

Use soil excess, groundwater and cumulative release in that order. Write the predicted final vector as

    H₂₄ + W (saved − H₁₂) + V (readings at 12, 18, 24 h).

H is the known evolution of the starting state without forcing. Require W nonnegative with unit column sums. The earlier [independent optimizers](Dual.md) omit saved release entirely. Adding a millimetre there has no effect on their predicted total. Here the total changes by one millimetre. With nonnegative W the worst induced gain is the largest row sum, attained by a common signed error.

Use the [cubic basis](Memory.md) of three afternoon cardinal quadratics and g. Let m and d be the morning and whole-day responses to g. The only restriction from g is Wm = d. For each cardinal polynomial take its full response minus W times its morning response as one column of V. These choices give exactness for the full cubic space. By conservation, summing the three components of each response integrates its forcing. The afternoon integral of g vanishes, so the entries of m and d each sum to 24 hours. The entries in each column of V sum to the corresponding integral of the cardinal polynomial over the afternoon, hence 2, 8 and 2 hours. This gives the exact accounting identity for arbitrary reports

    sum(final) = sum(saved) + 2 rate₁₂ + 8 rate₁₈ + 2 rate₂₄.

The initial homogeneous terms cancel in the total. Both W and V in the constructions below have nonnegative entries, so all effective weights on the six readings are nonnegative by the [noon rule](Clock.md). Their row sums on the six readings are fixed by exactness on constants. This preserves the sharp componentwise sample-error bounds. The accounting identity need not equal the true total under noisy inputs.

## Three sharp bounds

Indices start at one. The [rational calculation](check_joint.py) checks signs and all displayed roundings. In particular m₁ > m₂ > m₃ > 0 and d₃ > m₃. In every construction we specify rows one and three to fit their g responses. Unit column sums then force row two to fit as well.

**Total only.** The mean row sum is one. Set x = (d₁−m₂)/(m₁−m₂) and t = (d₃−m₃)/(m₂−m₃). Take

    x     1−x    0
    1−x   x−t    t
    0     t      1−t

All row sums are one. About 2.24% of a perturbation in saved release reappears in groundwater.

**Keep all release.** The last column must now be (0,0,1). Write the last row as (u,v,1) and let a,b be the morning and full responses to the midnight cardinal. Put r = d₃−m₃ and s = b₃−a₃. Exactness requires m₁u+m₂v = r. Since the final report occurs only in the direct afternoon term, a₁u+a₂v ≤ s is necessary even if only the effective sample weights are constrained. By the [same dual multipliers](Dual.md), u+v ≥ αr−βs. Set the inequality to equality, which determines u and v uniquely since the determinant is nonzero. Then use

    x       1−x    0
    1−x−u   x−v    0
    u       v      1

The last row attains the lower bound on its sum and dominates both others. This continuation still allows groundwater errors to affect soil.

**Only downstream.** Now the first row is (h,0,0), with h = d₁/m₁. In the last row m₁u+m₂v = r implies u+v ≤ r/m₂ = k by nonnegativity. The middle row must therefore sum to at least 2−h−k. Attain this with

    h     0      0
    1−h   1−k    0
    0     k      1

The middle row is the largest. This matrix constrains how errors in reported stocks propagate. It does not equal the homogeneous physical transition. It cannot overturn the [seven-reading requirement](Restart.md) for the physical additive restart or for independently changing cubic pieces. Conservation and downstream sensitivity alone do not certify realism of a learned transition.
