# Does the compression advantage persist for every upward hemisphere axis?

## Why restrict the axes?

In the [six-axis study](HorizonResults.md) the 5 mm comparison favoured Area on five axes. The downward hemisphere reversed that ranking. The universal claim over all axes therefore failed. Here we ask a narrower question after seeing those results. An upward axis h satisfies h_z ≥ 0, including equality. The tilted hemisphere still contains some below-plane lamps. This condition models the orientation of a distribution and does not introduce a visibility test.

Use exactly the earlier two 672-byte streams, analytic stamp at eight seconds, original block origin, 165 centres and clamped cosine. Keep the same two widths and share h across the patch. Freeze this protocol and the fixture checks before evaluating any new axes on the stamp. Preserve the original negative result.

## Reducing a field of responses to a function on a sphere

For each signed list at one centre use the notation of the [hemisphere identity](Horizon.md). In the difference of mean squared errors, Area minus Original, the axis-dependent terms can be collected by distinct unit normal n. Write

    G(h) = K + Σₙ bₙ · F(n,h)
    F(n,h) = sin β h − β n,    β = angle(n,h).

K is the centre average of the differences of the first two terms of that identity. It is independent of h. For each site list add wᵢ d/(3πN) to the vector coefficient of nᵢ for Area and subtract the corresponding quantity for Original, with N = 165. Keep distinct directions separate. Put B = Σₙ ‖bₙ‖. Collecting before taking the norms retains exact cancellations between lists.

## Controlling the space between sample directions

Follow a unit-speed great circle h with tangent v. Away from ±n write n = c h + s p with c = cos β, s = sin β and p a unit tangent vector. Let x = p·v. Differentiating gives β′ = −x, β″ = c(1−x²)/s and

    F′  = s(v + x p)
    F″ = −s(1+x²)h − 2cx v − c(1−x²)p
    ‖F″‖² = s²(1+x²)² + c²(1+6x²−3x⁴) ≤ 4.

The first derivative tends to zero at both exceptional points. Integrating the piecewise bound across either point keeps the derivative Lipschitz. The same first derivative formula bounds the differential on a unit tangent vector by two.

Parameterize h by polar angle θ in [0,π/2] and azimuth φ in [0,2π]. Meridians are unit-speed great circles. A parallel has speed sin θ and intrinsic acceleration of length sin θ cos θ, obtained by removing the radial part of its second derivative. Thus the pure second derivatives of G are bounded in magnitude by 2B and by 2B(sin² θ + sin θ cos θ) ≤ 3B respectively. At the pole the entire parallel is constant.

Linear interpolation on an interval of length δ with second derivative bounded by M has error at most Mδ²/8. This follows by comparing the interpolation residual to the two parabolas with zero endpoints and constant curvature ±M. Applying interpolation successively in both coordinates adds the two bounds because each interpolation uses convex weights. For every cell of side δ in both angles,

    min(corners) − 5Bδ²/8 ≤ G ≤ max(corners) + 5Bδ²/8.

The formula includes the equator, the azimuth seam and the pole. It does not require a mixed derivative bound.

## Numerical decision

Start with 16 polar and 64 azimuth intervals. Use the periodic seam and a single value at the pole. At each level track the largest sampled gap and its upper enclosure over the entire domain. Double both counts, up to 512 and 2048 respectively, subdividing only cells whose upper bounds may still reach −10⁻¹². Retain bounds on all discarded cells when reporting the global upper limit. Use the same refinement order for both widths. Stop on the first level with either a positive witness above 10⁻¹² or an upper bound strictly below −10⁻¹². Otherwise retain an unresolved result at the cap. For a constant field with B = 0, stop at the first level because no refinement can change the answer. A positive witness takes precedence over an unresolved bound. No smaller subdomain may replace an unresolved comparison.

The primary question concerns 5 mm. The centre sample is a secondary diagnostic only. Report B, depth, count of distinct sampled axes, largest sampled gap and its direction, upper limit and decision at each level. Enlarge every sample by ±10⁻¹³ in mean square units for the numerical decision. The interpolation bound is analytic. This allowance is a numerical guard, not an interval proof for the source data or transcendental functions.

Recover the five existing upward-axis scores within 10⁻¹³. Recompute each level's largest sampled gap from the uncollected signed lists via spherical polygons at all 165 centres. Use the decimal path for nearly coincident directions. Require absolute agreement within 10⁻¹³ and agreement on any positive witness after the guard. Check seam and pole, angular derivatives and interpolation on independent constructed fields. Withhold conclusions if any check fails. Report the failure over unrestricted hemisphere axes alongside any restricted success. This single stamp cannot establish performance on other materials or lighting laws.

Run `python -B normal-geometry/test_tilt.py` on invented coefficients before using a compressed surface.
