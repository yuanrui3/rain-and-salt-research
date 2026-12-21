# Does a tilted lighting hemisphere change the result?

**5 mm footprint.** The numerical upper limit favoured Area over the entire restricted domain.

**Centre sample.** At least one upward axis gave a larger error for Area.

We restricted the hemisphere axis to the equator and above after the [earlier six-axis diagnostic](HorizonResults.md) showed that the downward case reversed the 5 mm ranking. That failure over unrestricted axes stands. A tilted hemisphere still admits some lamps below the tangent plane. The new domain restricts the axis of a distribution of lamps, not each individual lamp.

The [plan](TiltPlan.md) fixed the analytic stamp, eight-second replay and original texture placement. Original and Area each take 672 bytes. Area changes only selector indices. The gap is Area minus Original in the mean squared error of the diffuse response to the stamp, averaged over 165 centres with a shared lamp. A negative value favours Area.

## Sampled directions and the space between them

The largest sampled gap and the upper limit are multiplied by a million. B is the unscaled sum of coefficient lengths. Each level uses four times as many azimuth intervals as polar intervals. Samples include previously evaluated directions. The reported upper limit retains earlier bounds on cells skipped during refinement.

| Width | Polar intervals | Samples | B | Largest sampled | Axis (x, y, z) | Upper limit | Decision |
|---|---:|---:|---:|---:|---|---:|---|
| 5 mm | 16 | 1025 | 9.642992e-05 | -0.048479333 | (-0.586103, 0.714169, 0.382683) | 0.53240768 | unresolved |
| 5 mm | 32 | 4097 | 9.642992e-05 | -0.048471273 | (-0.620440, 0.684550, 0.382683) | 0.096750555 | unresolved |
| 5 mm | 64 | 16385 | 9.642992e-05 | -0.048460431 | (-0.603453, 0.699570, 0.382683) | -0.012154899 | win |
| 0 mm | 16 | 1025 | 6.952668e-05 | 0.037669178 | (-0.490393, 0.402455, 0.773010) | 0.45649305 | witness |

A win requires the upper limit below −10⁻¹² before scaling. A witness requires a sampled value above 10⁻¹² after subtracting the numerical allowance. A positive upper limit alone cannot establish a reversal.

## Independent check

At every level the [scoring program](tilt_score.py) checked the direction with the largest sampled gap by integrating spherical polygons separately for each footprint. The [archive](tilt.txt) preserves both answers. The 10⁻¹³ allowance is a numerical safeguard. It does not certify floating-point rounding. The results apply to one synthetic patch and a clamped diffuse lighting law. They cannot establish performance under gloss, occlusion or camera movement.
