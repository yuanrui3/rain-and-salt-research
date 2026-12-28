# Does the direction of normal drift survive a change of frame?

Yes, on the original four folds. When we increased the training weight on the interaction between weather order and update schedule, the signed normal response became **less stable** with eight-bit frost. Its RMS drift rose from 101.929 to 120.335 microradians after parallel transport. The [original surface-frame score](../penalties/Path.md) had the same ordering.

We measured how much the wet-first minus dry-first response changed when two time steps ran in reverse order. A rotation shared by both normals can change the fixed-frame score even with no change in their opening angle. We carried the signed response along the sphere between the two midpoint directions before comparing it. An [invented example](README.md) shows how this can reverse a ranking.

## All four planned comparisons

Each difference subtracts the lower-weight RMS from the higher-weight RMS. E uses the original chords, C carries those chords and A carries signed arcs. Chord units are dimensionless. Arc units are radians. The table multiplies all three differences by one million. The final column gives the gap between the nearer ends of the two arc bounds in microradians, positive for an increase and negative for a decrease.

| Frost | Scored pairs | ΔE × 10⁶ | ΔC × 10⁶ | ΔA × 10⁶ | Signed gap |
|---|---|---:|---:|---:|---:|
| Eight-bit | All | +18.40529 | +18.40561 | +18.40553 | +18.39557 |
| Eight-bit | Omit 30 | +19.21902 | +19.21933 | +19.21925 | +19.20985 |
| Continuous | All | +1.84594 | +1.84497 | +1.84496 | +1.83166 |
| Continuous | Omit 30 | −0.37153 | −0.37268 | −0.37271 | −0.35689 |

The [geometric intervals](Plan.md) alone separated the two fits in every row. These are deterministic bounds from the site directions. They quantify no sampling uncertainty. In the closest comparison, removing pair 30 from scoring with continuous frost reversed the direction under all three measures. Changing the geometry did not explain that sensitivity. The agreement at these two endpoints does not extend to [every intermediate weighting](FrameShare.md). With continuous frost, the fixed chord changes ranking first, followed by the transported chord and then the transported arc.

## Scope and checks

We reused 164 inspected synthetic training pairs and 16 sites per pair, including clear sites. Omitting pair 30 left 2,608 observations without refitting. No alternative folds entered this check. The surface-frame score remains relevant for a fixed light. Neither metric tells us whether the difference is visible or whether either fit is accurate on new storms.

Run `python normal-geometry/test_bounds.py` and `python normal-geometry/test_geometry.py` for invented cases, then `python normal-geometry/score.py` from the repository root. The [two reconstructions](score.py) combine separate evaluations of the material with different formulas for the angle and transport. They share the synthetic inputs and fitting routine. Both passed the [planned checks](Plan.md), including the original E scores. The [complete rows](results.txt) give RMS values and bounds in unscaled units. The three signs on difference rows refer to E, C and A in order. The last sign records the interval decision.

## Why the sign matters

A shared rotation of two unit-length chords can give positive fixed-frame drift and zero transported drift. Reversing the second chord reverses the sign of the correction. Those corrections can cancel when pooled. The pointwise bounds use the absolute correction at each site before pooling. In the [symmetric rotation check](test_transport_sign.py), a midpoint rotation with cosine 0.8 and a reversed chord gives squared arc drift 4π²/9. Substituting the signed correction into the upper bound gives 64/15, below that measured value. The absolute allowance gives 16/3. Run `python normal-geometry/test_transport_sign.py` to check three rotations and reconstruct the table from both sets of printed endpoints.

A [constructed mixture](TransportMask.md) shows why checking only the pooled interval is insufficient. A deliberately incorrect upper bound failed at 14 of 16 sites while the pooled check still passed. We also checked the endpoints themselves in a second case where even the sitewise enclosure test missed the fault.
