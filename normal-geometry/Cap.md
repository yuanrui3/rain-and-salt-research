# A tilt limit alone gives a different orientation budget

A surface mark follows the shortest rotation between consecutive unit normals. Suppose only the number of steps and a limit on tilt are known, the initial and final normals are vertical, and the decoder already knows the initial mark. How many bits specify the final direction to within 1% of the mark length?

For **60 steps with at most 10° tilt**, the sharp answer is **seven bits**. Five bits suffice for [twenty triangular excursions](Loop.md) over the same number of steps. Returning to vertical between excursions was a substantive constraint. If instead every step turns the normal by at most 2°, **four bits** suffice and three fail. All three statements concern an orientation of known fixed length at one site, with the path available to the encoder.

## One edge in a shared frame

Write z for vertical. At each normal p, use the frame obtained by the shortest rotation from z. The angle added to a direction in this frame by moving from p to q is the twist around the loop z → p → q → z. Successive twists add since the intervening trips from a vertex to z and back cancel.

Let the tilts of p and q be α and λ. Set u = tan(α/2), v = tan(λ/2) and let D be the change in azimuth from p to q. Then the signed twist is

    ω = 2 atan2(uv sin D, 1 + uv cos D).

Here is a derivation. Set the first azimuth to zero by a rotation about z. Write scalar-first quaternions for the two frames, omitting positive normalization factors independent of the twist,

    P = (1, 0, u, 0),    Q = (1, −v sin D, v cos D, 0).

Every rotation from p to q can be written as Q (cos t, 0, 0, sin t) P⁻¹ with normalized frames. Its scalar part is proportional to

    (1 + uv cos D) cos t + uv sin D sin t.

The shortest rotation maximizes this scalar after choosing the positive quaternion sign, because the scalar is the cosine of half the rotation angle. The maximizing t gives ω = 2t. For tilts below 90° the first coefficient is positive. If either normal is vertical, the answer is zero regardless of azimuth.

## Exact range without a speed limit

For tilt at most β < π/2 let R = tan(β/2). In the complex plane, 1 + uv exp(iD) lies in the disk of radius R² about 1. A ray tangent to that disk gives the largest absolute argument, asin(R²). It is attained at u = v = R and cos D = −R². The two edges touching z contribute zero. For n ≥ 2 steps the attainable twists modulo a full turn fill [−H,H] with

    H = min(π, 2(n−2) asin(R²)).

To attain the positive extreme before wrapping, put every interior normal on the rim and use that same azimuth increment at each step between them. Decreasing the increment continuously to zero and reversing its sign covers every intermediate value in both directions. The [arc covering argument](Loop.md) now gives the exact worst error divided by mark length for k bits as 2 sin(H/2^(k+1)).

For 60 steps at 10°, the maximizing increment is about 90.439° in **azimuth**. H is 50.873°. Six bits allow 1.3873% worst error, seven allow 0.6937%. These large azimuth changes need not be plausible in an evolving film. We therefore also bound the angle between successive normals.

## Adding a maximum turn per step

Write c = cos β and let the actual angle between adjacent normals be 2δ. With z-components p_z and q_z, the edge formula gives

    tan(|ω|/2) = |z·(p × q)| / (1 + p·q + p_z + q_z).

This follows by substituting the half-angle identities. The unit midpoint m of p and q has m_z ≥ c/cos δ. The cross product is perpendicular to m and has length sin(2δ). Project z onto that perpendicular plane to bound the numerator. Using p_z + q_z ≥ 2c for the denominator gives

    tan(|ω|/2) ≤ sin δ √(cos²δ − c²) / (cos²δ + c).

Equality is possible with both normals on the rim at that separation. Thus to find the largest twist for turns up to γ, take the rim azimuth

    D* = min(acos(−R²), 2 asin(min(1, sin(γ/2)/sin β))).

This uses sin δ = sin β sin(D/2) on the rim, and the argument of 1 + R² exp(iD) increases until cos D = −R². Assume 0 < β < π/2 and 0 < γ ≤ π. Write w for the positive twist at D*.

The half-width is at most min(π,(n−2)w). A constructive inner interval has half-width min(π,(n−2j)w) when j = ceil(β/γ) and 2j ≤ n. Spend j steps reaching the rim along a meridian, take n−2j rim steps and return along the last meridian in j steps. The radial legs add no twist. Vary the rim increment between −D* and D* to fill the interval. This gives bounds even when the ramp does not maximize the total.

For β = 10°, γ = 2° and n = 60 the inner and outer half-widths are about 0.15194 and 0.17625 radians. Three bits fail even on the inner interval. **The outer interval fails to certify four bits.** At four bits its worst error exceeds 1%. The edge maximum is too generous when the path has to climb from vertical and return.

The lower conclusion has ample slack. On the rim take steps of exactly 2°. The equality formula above gives tan(|ω|/2) > 0.017 × 0.17 / 2, using sin(1°) > 0.017, sin(1°) < 0.018 and sin(10°) > 0.173. Hence each of 50 rim steps can contribute over 0.0028 radians. The attainable half-width exceeds 0.14, so even the best eight directions incur at least 2 sin(0.14/16) > 0.01 relative error.

## Certifying four bits without sampling trajectories

We bound all paths by retaining the tilt bin of the current normal. Write x = sin²δ, M = (p_z + q_z)/2 and D₀ = |p_z − q_z|/2. Expanding the squared determinant of z,p,q gives

    |z·(p × q)|² / 4 = x(1−x−M²) − (1−x)D₀².

This keeps the price of changing tilt. For each pair of bins take lower bounds m on M and d on D₀, using the minimum vertical components and half the gap between the vertical intervals. With x ≤ s = sin²(γ/2), put y = min(s,(1−m²)/2). Then

    |ω| ≤ 2 √max(0, y(1−y−m²) − (1−s)d²) / (1−s+m).

Indeed y maximizes the concave quadratic on [0,s]. We used atan(t) ≤ t for t ≥ 0. A negative upper bound on the squared determinant excludes the edge. Keeping it with weight zero can only increase the maximum over paths.

Divide [0°,10°] into 160 closed equal bins. The path starts at step one in any bin touching [0°,2°], at zero cost. For each of the 58 interior edges, add its bound and retain the largest sum reaching each destination bin. Omit only pairs with a minimum tilt separation above 2°. Finish in any bin touching [0°,2°]. Each actual trajectory is represented. The bound even permits different tilts in the same bin at the end of one edge and the start of the next.

The [integer calculation](turn_bound.py) encloses π with alternating sums for 16 atan(1/5) − 4 atan(1/239). It bounds cosine at each endpoint with alternating Taylor sums through degrees six and eight, rounds the intervals outward to units of 10⁻¹² and rounds s up. It evaluates the expression with integers and rounds the square root and edge cost up. The total upper bound in radians is

| Bins | Upper bound |
|---:|---:|
| 40 | 0.161937398452 |
| 80 | 0.160248902492 |
| 100 | 0.159879573774 |
| 160 | 0.159303517864 |

The 160-bin certificate gives relative error at most 0.159303517864 / 16 < 0.01. Thus the exact bit count is four even though the exact maximum angle remains open. The [independent check](test_cap.py) uses floating trigonometry for every admitted bin pair and two symmetric half paths. Its agreement is a diagnostic. The outward calculation supplies the guarantee.

## Scope

These budgets assume a deterministic decoder that preserves length, a continuous directed mark and fixed-length codes. The 1% threshold is a numerical example. It has no perceptual calibration. No bytes for material state, endpoint normals, shared conventions or finding the trajectory are counted. A mark anchored in a fixed texture frame need not follow this update at all.

Run `python normal-geometry/test_cap.py` and `python normal-geometry/turn_bound.py` for independent frame transports, a finite path search, extremal constructions and decoder checks. All paths are invented.
