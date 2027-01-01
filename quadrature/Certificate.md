# A higher sampled cover can mean less foliage

On the original four-ring survey a patch with 48 hits can have less projected cover than one with 32 hits, even under a continuous and bounded radial boundary. Under the same assumed slope, 16 versus 48 hits *does* certify an ordering when every hit lies in a complete inner ring. The distinction depends on a geometric assumption and where the hits occur.

## Conditional bounds

Use the [prespecified model](CertificatePlan.md). For each azimuth a in units of π/8, foliage covers the radial interval 0 ≤ u < t(a) in squared projected radius. The projected fraction equals the angular mean of t. Assume t is periodic and Lipschitz with bound λ per unit azimuth, where 0 ≤ λ ≤ 1/8. Real crowns can have holes and discontinuities. There is no such measured bound here.

Let m be the number of completely hit inner rings, all outer rings completely missed, with m in {1,2,3}. The last hit occurs at l = (2m−1)/8 and the first miss at b = (2m+1)/8. Each of these rings samples all integer translates of one angular phase. For each angle let dₕ and dₘ be the shortest circular distances to the nearest last-hit and first-miss sample respectively. The hit convention gives

    l − λdₕ(a) < t(a) ≤ b + λdₘ(a).

Both distances are triangular waves with period one, height 1/2 and mean 1/4. The upper boundary is feasible. The lower boundary plus any sufficiently small positive constant is feasible. Indeed the excursions never exceed 1/16, smaller than one radial step of 1/4, and neither extreme leaves [0,1]. All other rings satisfy their original labels. Thus the sharp area range is (l−λ/4, b+λ/4]. Every interior value is attainable by convex interpolation. The lower endpoint is excluded because equality at a sampled hit would record a miss.

| Complete inner rings | Estimate | Constant boundary | Slope bound 1/8 |
|---:|---:|---:|---:|
| 1 | 1/4 | (1/8, 3/8] | (3/32, 13/32] |
| 2 | 1/2 | (3/8, 5/8] | (11/32, 21/32] |
| 3 | 3/4 | (5/8, 7/8] | (19/32, 29/32] |

The 39% and 61% caps give m = 2. A 70% cap gives m = 3. Under a constant boundary even adjacent bins order strictly. At slope 1/8 the adjacent ranges overlap while the first and third are separated by more than 3/16.

## Concrete reversal

Write d(a) for distance to the nearest integer. At the critical ring u = 5/8, the sample azimuths are integers. Consider

    t₂ = 5/8 + d(a)/8
    t₃ = 5/8 − d(a)/8 + 1/64.

The first boundary misses that ring exactly, and the second hits it. Their area difference is 3/64 in favor of the patch with fewer hits. This reversal does not require a tie. Lower t₂ uniformly by 1/128 and the original masks still hold with a difference of 5/128. A hit at 5/8 and miss at 1/8 along the same direction would instead invalidate the radial model entirely.

The [exact check](certificate.py) covers the seam, triangular mean, constant case, perturbed lower envelope and separated margin. Its first invocation used the wrong half-sector phase for the first miss and failed the ring-membership assertion. Both boundaries must reference ring index two at phase zero. The corrected version passed. Run `python3 -IB quadrature/certificate.py` from the repository root. This diagnostic supplies no bound on direct sunlight, habitat response, or actual route utility.
