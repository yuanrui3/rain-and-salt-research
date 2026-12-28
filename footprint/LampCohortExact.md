# The first failure over all lamp mixtures

[Design](LampCohortExactPlan.md) · [Exact result](lamp-cohort-exact.txt) · [Calculation](lamp_cohort_exact.py) · [Independent check](test_lamp_cohort_exact.py)

For the [archived synthetic responses](LampCohortReplay.md), the nearest failure of the reversal moves about **0.1813% of total lamp weight**. At phase 83, moving that amount from lamp 7 to lamp 5 puts the retained-site decrease exactly at the strict decision threshold. No combination moving less weight can fail either condition in any of the 201 phases.

This is a distance in the space of lamp weights. The lamps, their sum, the 11- and 12-second observations, and the 10⁻¹² threshold all stay fixed. The exact fraction describes a numerical fixture. A physical light need not admit that precision.

## Why the two sides meet

The [earlier bound](LampCohortRadius.md) brackets the first failure between a and b. Let Lₐ and Lᵦ denote the smallest certified retained-site margins at the two endpoints. The line between them reaches zero at

    t = (b Lₐ − a Lᵦ) / (Lₐ − Lᵦ).

Every vertex follows an affine path in the radius. Its concave lower bound stays above the chord joining its endpoint values. Those values in turn dominate the two minima. The observed increase remains strictly certified across the bracket. The retained decrease stays strictly certified below t, including smaller radii covered by the first bound.

Endpoint agreement alone would not prove failure at t. A change of sign inside an absolute value could bend the response away from the chord. For phase 83 and the transfer from 7 to 5, none of the 48 contributing terms vanishes inside the bracket or at its ends. The actual retained margin agrees with the lower minima at both ends and is affine throughout. It therefore reaches zero at t.

An independent calculation evaluated all 201 × 133 phase and vertex combinations directly at the rational radius, including the center. All four margins were nonnegative. Only the retained lower and actual margins at phase 83, transfer 7 to 5, tied zero. A separate test constructs a bent response that would defeat an interpolation-only argument.
