# An independent check from the directions that light every normal

The [directional integral](Hemisphere.md) uses cancellations between spherical polygon moments. Here is a separate numerical check for the special case of four upward unit normals and an upper hemisphere of lamp directions. It uses only Cartesian components. It does not choose a different scoring rule.

Let s be the largest length of a horizontal normal projection and let t be the lamp's vertical component. If t ≥ s then all four dot products are nonnegative. In the worst azimuth the dot product with a normal of horizontal length r is at least

    t√(1−r²) − r√(1−t²),

which is nonnegative for t ≥ r. On this cap the response difference is exactly ℓ·d with d = n₁−n₂−n₃+n₄.

For uniform directions on the upper hemisphere, t is uniform on [0,1]. The azimuthal mean of (ℓ·d)² at fixed t is (1−t²)‖d_xy‖²/2 + t²d_z². Integration over [s,1] gives the cap contribution

    C(d) = (1−s)²(2+s)‖d_xy‖²/6 + (1−s)(1+s+s²)d_z²/3.

Over [0,s], write the square root of the corresponding integral as

    B(d) = √(s(3−s²)‖d_xy‖²/6 + s³d_z²/3).

The clamped cosine is 1-Lipschitz in the dot product. Thus the norm of a single clamped difference on the belt is at most B of the normal difference. Group the four terms into two differences and use the triangle inequality in either pairing. With Q the mean squared clamped contrast,

    C(d) ≤ Q ≤ C(d) + min{B(n₁−n₂)+B(n₄−n₃), B(n₁−n₃)+B(n₄−n₂)}².

Both integrals use the full hemisphere normalization. No conditioning on the area of the cap or belt is needed. The lower bound can be zero despite a nonzero Q. The [independent check](lamp_bounds.py) allows 10⁻¹⁴ absolute slack for binary64 arithmetic. It can reject an impossible value but cannot certify every digit or distinguish close scores.
