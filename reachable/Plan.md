# Can the pond solver produce the equal shifts in the frost argument?

The [curvature analysis](../penalties/Curvature.md) predicts a change in a material contrast even when the underlying two-component contrast is invariant. Its [finite grid](../penalties/Equal.md) included states the physical code need never visit. Here we ask if one fixed pair of weather histories starting from the same liquid state can realize the mechanism. We will construct a diagnostic example, not estimate prevalence or tune a solver.

## Fixed histories

Use the released [ice cell](../transition/cell.py). Begin at heat +0.08 mm ice equivalent and zero rime. All three events have offshore 0, fetch 1/2, water 1 °C, solar proxy 0, cloud 0, wind 0, humidity 80% and extra frost 0. The histories consist of W then D, or D then W, followed by C.

| Event | Minutes | Air °C | Rain input |
|---|---:|---:|---:|
| W | 96 | 1 | 1 |
| D | 96 | 0 | 0 |
| C | 32 | −3 | 0 |

This is a purpose-built clear night. W and D have different heat flux but deposit no rime. C favours rime. Take the histories through W and D with the ten-second replay. Only vary the two single coarse steps over C. Compare a split after eight minutes to one after sixteen. Repeat with a split after twenty-four minutes as a reflected control. Every duration is an eight-minute multiple. This differs from the [earlier penalty comparison](../penalties/Plan.md), which reflected a split without changing the unordered step lengths.

For a quantity X use (WD minus DW at 16) minus (WD minus DW at 8). Also compare 24 against 8. Report both final states in each scheduling condition, physical contrast drift, continuous frost drift, nearest-byte drift in integer codes, and frost drift after dividing codes by 255. Use the existing pre-mask frost function. Always include rounding, even if it removes the effect.

## Mechanism and checks

While frozen, heat changes by the time integral of its constant rate. The single-step rime error relative to deposition level is multiplied by 1−kt for duration t in hours when kt < 1. Two steps with a fixed sum and different products thus shift both histories by the same amount if they start with the same rime. For common duration T, initial rime r, deposition d and splits u and v, this shift is

    Δr = (r−d) k² [v(T−v) − u(T−u)].

If the branches end with ice thicknesses p and q, independent of the split, continuous frost contrast drift must be exactly

    0.85 Δr [s(p / 1.6) − s(q / 1.6)]

where s is the clipped cubic smoothstep. Exhibit all factors and check both identities with rational arithmetic. Confirm equal rime on entering C, continuous ice through C, positive unsaturated thicknesses and applicability of the uncapped multiplier. Without all conditions, report the construction failed. Primary success requires exactly zero drift of both physical coordinates and nonzero exact continuous frost drift. Exact symmetry under split reflection is a negative control.

For W and D compare ten-second rational stepping with the geometric solution of the implicit liquid update up to the first ice step, followed by linear growth. Retain the unsmoothed transition step exactly as in the code. Verify rates and states using the released vector implementation to absolute tolerance 10⁻¹² and verify byte codes exactly. Repeat with two-second stepping through W and D and report whether the signs agree. Also split C with the continuous integrator starting from the original ten-second entries. Require all continuous-integrator drifts to agree with zero within 10⁻¹² before packing. Check rounding separately. Do not use either control to select a different example.

## Surface consequence

On the ten-second histories evaluate the [released material interface](../shelter/check.py) with its fixed 16 sites, phase 100, analytic target and frozen network. Keep the same branch gate across schedules using the ten-second reference through C. Repeat with both gates equal to one to separate unequal coverage from variation in the frost map. Cross both with continuous and byte inputs. Report RMS over sites of the roughness drift and Euclidean normal drift in a common tangent frame. Include 24 versus 8. Verify signs before taking norms by subtracting first within histories and then within schedules. Check the analytic and learned material implementations independently to 10⁻¹². Treat material drift ≤10⁻¹² as numerical zero. A nonzero material value alone cannot establish visible flicker or an advantage for either renderer.

No storm groups, model selection, new observations or parameter searches. Publish the design before evaluating this weather pair. Retain the result even if no difference survives rounding or the proposed example fails.

Run `python -B reachable/test_identity.py` from the repository root to check 792 synthetic heat cases and 2,592 instances of the two-step identity. These checks include a step landing exactly on zero, overshoots, saturation and equal splits. They use no weather records.
