# How rapidly does the lighting discrepancy disappear on a nearly flat patch?

Take the four normals (±a, ±a, c), in sign order ++, −+, +−, −−, with c = √(1−2a²) and 0 < a < 1/√2. Give them weights +1, −1, −1, +1. The signed vector sum vanishes for every a. Let Q be the [hemisphere mean square](Hemisphere.md) of the clamped diffuse response difference.

For this family the leading term is cubic in a.

    C c⁴ ≤ Q/a³ ≤ C/c,     C = 32(√2−1)/(9π).

Thus RMS drift is asymptotic to √C times a to the power 3/2. The nonzero difference in illumination comes from a shrinking set of grazing directions. For a lamp elevation separated from the horizon by any fixed positive angle, this family eventually gives exactly zero drift.

## Direct calculation

Write the lamp as (ρ cos φ, ρ sin φ, z) with ρ = √(1−z²). The uniform hemisphere mean uses uniform z in [0,1] and independent uniform azimuth φ. At a fixed azimuth put

    P = |cos φ| + |sin φ|,    R = ||cos φ| − |sin φ||,    r = cz/(aρ).

The absolute response difference is aρ times

    g(r) = max(0,P−r) − max(0,R−r).

To see this, reflect into the first quadrant, which can change only the sign of the difference. The four unclamped terms reduce to r±P and r±R. The two P terms have positive weights and the two R terms negative weights. After clamping, their common linear contribution cancels.

Changing the integration variable from z to r gives the azimuth-specific mean square

    a³ ∫₀ᴾ g(r)² c⁴ / (c²+a²r²)^(5/2) dr.

Since c² ≤ c²+a²r² ≤ 1 over the integration range, the weight after g² lies between c⁴ and 1/c. Integrating the squared constant part and then the squared ramp gives

    ∫₀ᴾ g(r)² dr = R(P−R)² + (P−R)³/3.

By eightfold symmetry its azimuthal average is

    (16/π) ∫₀^(π/4) sin² φ (cos φ − sin φ/3) dφ = C.

This independent calculation needs neither spherical polygon moments nor numerical integration of a narrow band. It checks one family of invented directions. It does not assert a universal exponent for fitted materials or a visible effect. Run `python normal-geometry/test_grazing.py` to check the bounds and the limiting coefficient on nearly coincident normals.
