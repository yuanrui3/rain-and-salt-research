# Which continuous normal changes disappear inside a stored code?

The [joint results](JointResults.md) found one site per decoder with a single stored normal across all 256 inputs. That result concerns equality of codes. This retrospective test asks about the continuous normals inside each code and the tradeoff when one reserves an exact zero. Freeze before evaluating either encoding's continuous errors on calibration data.

## Fixed inputs and alternatives

Reuse both decoders and all normal vectors in the [joint protocol](JointPlan.md) at the same 16 sites. Verify matching independent shader outputs and use the original binary64 components as exact rationals for rounding. Keep the same 256 frost inputs, including zero. No fitting, masks, new weather or image claims.

* A uses the original three bytes. For each component x round 255(x+1)/2 half up and decode k to (2k−255)/255.
* B uses three signed channels, each with 255 levels. Round 127x to nearest with exact ties away from zero, and decode k to k/127. The remaining byte pattern stays unused. No dithering or special casing of the pole.

Normalize the three decoded components together for direction measurements. Group by the three integer codes before normalization. Stop on zero length. At each site compute the largest angle between the original and its decoded direction, and the largest angle between any two original directions in the same group. Use zero for the second metric when every group is a singleton. Count constant sites, distinct code triples, and unordered within-group pairs. Retain all sites, including constant ones. Verify A reproduces the constant-site totals in the original comparison.

## Decision and checks

At a site B succeeds only if its maximum reconstruction error is lower by more than 10⁻¹⁰ radians and its largest hidden angle is no higher than A's plus 10⁻¹⁰ radians. The primary criterion requires success at nine or more neural sites. Report each component condition separately and jointly, preserving misses, with analytic controls separate. For each decoder and encoding report minimum, median and maximum across sites of each maximum angle in milliradians, total within-group pairs, total distinct triples summed over sites and number of constant sites. Average the middle two values for even samples. Report the zero-input reconstruction angles separately. This test does not measure perceived image quality or recommend a game texture format.

Compute angles by atan2 of cross product magnitude and dot product. Recheck extrema with twice the arcsine of half the normalized chord. Compare within 10⁻¹¹ radians. Independently enumerate all unordered input pairs and compare triplet membership and counts with grouping. Check rounding against decimal arithmetic. Stop on disagreement.

## Synthetic controls

The [implementation](normal_cells.py) must reject a zero input or decoded direction. At the pole (0,0,1), A gives an angular error of atan(√2/255) because both transverse components decode to 1/255. B gives zero. For tilts of ±0.001 radians in the xz plane, A separates the two inputs while B maps them together. These examples show why reconstruction error and the largest angle hidden in one code need separate checks.

Run `python contact/test_normal_cells.py` for these controls. On the calibration tables require the zero-input normals to equal the pole within 10⁻¹² per component and report the minimum and maximum zero-input angles per group. Use six decimal places in milliradians for reported angles and perform decisions before rounding.
