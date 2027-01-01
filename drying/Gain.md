# A constant lamp error can mimic an evolving material

In the [diagnostic model](Plan.md), three calibrated lighting directions can distinguish amplitude from width locally in a simplified lobe. What happens when each lamp has its own unknown multiplicative gain, fixed across two exposures? In a [constructed example](GainPlan.md), the same six readings admit both constant width and changing width with **less than 5% gain error**. Taking the ratio over time cancels gain but leaves an unknown starting specular amplitude in the denominator.

## Constructing the ambiguity

Keep the normal and view vertical. Use directions indexed by j with xⱼ = 2⁻ʲ equal to the half-angle cosine raised to power 16. The incidence cosine is 2xⱼ^(1/8) − 1, strictly positive for j = 1,…,5. Divide out this known incidence. The reference brightnesses are

    Aⱼ = 0.3 + 0.5 xⱼ
    Bⱼ = 0.4 + 0.3 xⱼ.

The alternative starts at the same exponent 16 and diffuse amplitude 0.3, with specular amplitude u. Its final brightness before gain is v + w tʲ where t = 2^(−p/16), so t ≠ 1/2 changes the exponent. Exactly matching the first exposure fixes each gain at gⱼ = Aⱼ / (0.3 + u xⱼ). The second exposure must then satisfy

    Hⱼ(u) = (Bⱼ / Aⱼ) (0.3 + u xⱼ) = v + w tʲ.

For three directions, H₃−H₂ = t(H₂−H₁) is linear in u. Solve for u, then w from the first difference and v from the first level. Check both levels with each fixed gain. The [three prespecified cases](gain.py) gave the following exact coincidences in directions 1–3. The fourth direction uses its own gain matched at the first exposure. Its error below is alternative minus reference after division by incidence.

| t | Maximum deviation from unit gain, first three | Fourth error |
|---:|---:|---:|
| 0.49 | 3.4471% | +0.00005047 |
| 0.50 | 0% | 0 |
| 0.51 | 4.0751% | −0.00008025 |

All amplitudes and gains are positive. Neither prespecified changed exponent fits a 1% gain envelope. That does **not** certify width at 1%. At t = 1/2 the coefficient of u is nonzero, and the reconstructed positive amplitudes and gains are continuous near that point. For any strictly positive tolerance a sufficiently small change of t therefore fits.

## Why a fourth direction needs calibration too

The following [additional calculation](four.py) was developed after the three cases. The fourth direction rejects the two specified alternatives, but it does not in general identify the exponent. A necessary condition is

    (H₃−H₂)² − (H₂−H₁)(H₄−H₃)
        = (69579/103052776)(u−1/2)(u−1408/4295) = 0.

Both sides are polynomials of degree at most two, checked exactly at three distinct arguments. The first root gives the original exponent. The second gives t = 22/53, v = 106681/266290 and w = 446631/2929190. Direct substitution matches all eight levels with one fixed gain per direction. Its largest gain is 9449/7970, around 1.186. A 5% bound excludes this second solution under the fixed initial normalization. A fifth direction misses by 6237/59887880, about 0.0001041. Those residuals have no established detectability threshold.

For the constant-exponent reference, five distinct positive half-angle factors suffice in exact arithmetic. Cross-multiplying the two time ratios gives a linear combination of the powers 1, x, x², xᵏ, xᵏ⁺¹ with k = p/16 > 0. For k ≠ 1 the highest power has nonzero coefficient because all specular amplitudes are positive. Such a combination with m distinct nonzero terms has at most m−1 distinct positive roots. Divide out the smallest power, differentiate and use Rolle's theorem inductively. Coincident powers only reduce m. Thus the two ratio functions cannot coincide at five distinct positive factors for k ≠ 1. Repeating an azimuth at the same factor adds no new root.

This proof assumes fixed geometry, known starting exponent, one scalar channel, a single lobe, no clipping or additive offset and exact measurements. It does not treat two independently changing reference exponents, unknown tilt, noise or within-sweep drying. The example uses invented lamps, unrelated to the held fourth camera. No clay or cement data were opened. The earlier exclusion and calibration requirements stand. Reproduce from the repository root with `python3 -IB drying/gain.py` and `python3 -IB drying/four.py`.

A [separate substitution](Receipt.md) checked all ten paired equalities by cross-multiplying level equations with the already derived parameters. Each equality failed after the specified single-amplitude change. All three next-direction mismatches matched exactly. Reproduce with `python3 -IB drying/receipt.py`.
