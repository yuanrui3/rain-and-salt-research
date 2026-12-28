# A better prediction for each history can give a worse difference

In the [constructed save example](README.md), the early schedule predicts the final roughness more accurately for **each** history. Yet the late schedule predicts the difference between histories more accurately. Both statements hold for every registered site of either material, provided the same readout evaluates the predictions and the fixed reference packets.

The same ranking holds for unit normals wherever the site's tangent slope is nonzero. A flat site ties. These statements compare the effects of changing the state inputs. The [training comparison](../penalties/PatchCancellation.md) instead changes penalty weights and measures error against an analytic target when predictions come from a neural material. The present calculation cannot explain which storms drive that result.

## Only three values are needed

At minute 32 the fixed reference has coverage code 33 in both histories. The predicted codes are 33 and 32 under the early schedule, and 32 and 31 under the late one. Every frost byte equals one. Let U denote the output distance between codes 33 and 32, V between 32 and 31, and W between 33 and 31. Use absolute distance for roughness and Euclidean distance for unit normals. The reference response is zero.

| Wet / dry timing | Wet error | Dry error | Mean endpoint error | Response error |
|---|---:|---:|---:|---:|
| Early / early | 0 | U | U/2 | U |
| Late / late | U | W | (U+W)/2 | V |
| Early / late | 0 | W | W/2 | W |
| Late / early | U | U | U | 0 |

For both channels, except flat normals, W > U > V > 0 and W ≤ U+V < 2U. Thus early / early minimizes endpoint error, while late / late gives the smaller response error of the two shared schedules. The last two rows allow the timing to depend on the history. In particular, late / early exactly matches the reference response by making the same error twice. This does not demonstrate a better policy for comparing histories under common timing.

## Roughness

Let a, b and c be the three envelopes g(C)/255 for coverage codes 33, 32 and 31 respectively. The smoothstep g is increasing and strictly convex across this range. At fixed frost the coefficient multiplying the envelope is shared and positive. Hence W = U+V and

    U/V = (a−b)/(b−c) = 126013/120943.

Early response error is about 4.19% higher even though late mean endpoint error is about 2.96 times the early mean. These are ratios of very small mathematical distances. The absolute roughness change is less than 2.4 × 10⁻⁷.

## Unit normals

With the same frost, phase and site, the tangent direction is fixed. Write k for the length of its slope vector before envelope scaling. Component clipping gives k² ≤ 2(0.14 × 1.5)² = 0.0882. The normal at envelope e has tilt arctan(ke). For k > 0 the three normals lie on one circular arc, ordered by e. The outer chord W is longest. Chord length and tangent of the angular increment are both strictly increasing for these angles, which are below π/2. Comparing the two neighboring chords therefore amounts to testing

    (a−b)(1+k²bc) > (b−c)(1+k²ab).

After subtraction this expression is affine in k². The [exact check](ranking.py) proves strict positivity at both ends of the allowed interval. It follows that U > V for every nonzero allowed slope, including directions outside the numerical examples.

For a quantitative bound, the normal changes at speed k/(1+k²e²) with envelope e. Its projection onto the unit tangent direction changes at speed k/(1+k²e²)^(3/2). Bound the chord from above by arc length and from below by projected distance. For r = 126013/120943 this yields the slightly relaxed rational bounds

    r/(1+0.0882 a²)² ≤ U/V ≤ r(1+0.0882 b²)².

Both fall between 1.04192057 and 1.04192058. No positive lower bound on the absolute normal change follows because k may vanish.

## What breaks the conclusion?

A common reference contrast remains zero even if its readout differs from the predictor's. The endpoint comparison is more demanding. Write ρ for the target roughness coefficient divided by the prediction coefficient at this site. The normalized target is ρa. Early is closer on the wet history when ρa exceeds the midpoint of a and b, and on the dry history when it exceeds the midpoint of b and c. The mean comparison cancels the shared middle error, leaving the midpoint of a and c. Equality at a midpoint gives a tie for that comparison.

| Early has lower error for | Required ρ, rounded |
|---|---:|
| Wet history | > 0.958524 |
| Mean of both histories | > 0.918717 |
| Dry history | > 0.877241 |

For normals use the same cancellation. The early mean is lower exactly when the target unit normal has positive dot product with the difference between the predicted normals at codes 33 and 31. Squaring the two remaining distances proves the claim since both predicted vectors have unit length. A flat target and nonflat prediction reverse both endpoint rankings.

These are conditions on possible outputs, not measurements of the fitted coefficients. With a shared reference mask the four predictions have identical inputs, so both schedules tie regardless of ρ.

Changing site across the two histories can even remove the early predicted contrast. Taking the wet coefficient as 0.42 and the dry coefficient as 0.42 a/b makes the early predictions agree and the late predictions differ. This illustrates why site registration is necessary. It is outside the fixed-site comparison above.

Run Python on ranking.py and test_ranking.py. The latter computes errors from individual branch residuals, checks the four assignments, and includes flat, collapsed-input, target mismatch and changed-site controls. All calculations use the constructed codes only.
