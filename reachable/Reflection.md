# When reversing two steps cannot hide drift in the frost response

The [constructed pond](Results.md) had exactly the same physical contrast under two schedules and different frost contrasts. Those schedules used different step lengths. The [penalty experiment](../penalties/Plan.md) reversed the same two lengths. For the uncorrected cell, that distinction matters.

**Result.** Fix two incoming states, a single constant forcing and two lengths 0 < x < y in hours. Use one discrete update per length. Suppose the shorter step does not saturate rime relaxation (kx < 1). If reversing the steps leaves the difference between the histories in **both thickness and rime** unchanged, it also leaves the difference in continuous frost unchanged. The same implication holds for any common deterministic encoding of that frost, including byte rounding. Equality of the signed heat and rime contrast also suffices.

This is an exact statement about the [discrete equations](../transition/cell.py). A [separate bound](Near.md) addresses nearly equal contrasts and a [material design](Transmission.md) specifies the downstream test. It does not apply to the learned corrections.

## The two updates

Let h be signed heat, with thickness max(−h,0). Rime r is zero without ice. For one step of length t put z = h + at. The new heat is z for z ≤ 0 and z/(1+bt) otherwise. With negative new heat the new rime is r + min(kt,1)(d−r). Otherwise reset rime to zero. Here b > 0, k ≥ 0 and 0 ≤ d ≤ 1. Continuous frost is 0.85 times rime times a fixed function of thickness.

If a ≥ 0, both schedules agree on whether initially frozen ice survives. If it survives, the heat increments add and the rime relaxation factors multiply in either order. Otherwise both observations are ice free. Liquid heat may differ but frost cannot. With a < 0, initially frozen states stay frozen and their updates commute. It remains to analyze initially liquid states that cool.

## Only two intervals can produce a nonzero shift

Write a = −c with c > 0, X = cx, Y = cy, Z = c(x+y+bxy), u = min(kx,1) and v = min(ky,1). A shift below means the result of x then y minus the result of y then x. For 0 ≤ h < X both first steps freeze the cell and the two updates commute. At h ≥ Z neither schedule finishes with ice. Both liquid endpoints then equal (h−Z)/[(1+bx)(1+by)].

For the remaining inputs, substitution gives

| Initial heat | Heat shift | Rime shift |
|---|---|---|
| X ≤ h < Y | −bx(h−X)/(1+bx) | −d u(1−v) |
| Y ≤ h < Z | (h−Z)[1/(1+bx) − 1/(1+by)] | d(v−u) |

Both endpoints are frozen in these rows, so the thickness shift is the negative of the heat shift. In the first row only the longer first step creates ice immediately. In the second row neither first step creates ice. Landing exactly at zero produces no rime, which explains the closed left endpoints.

With k > 0, d > 0 and kx < 1, the second rime shift is positive and the first is nonpositive. Within each row the heat shift is strictly monotone in h. Thus two histories with the same nonzero shift in thickness and rime must start in the same row at the same heat. Both began without rime. They are identical, so their frost contrast is zero under either schedule. If the shared shift vanishes, each history retains its own thickness and rime and hence its own frost. When d or k vanishes, initially liquid states produce no rime and initially frozen states still commute. This proves the result.

## How restrictive is the assumption?

The [training generator](../transition/rollout.py) supplies no rain in the common block, solar input at most 0.15 and air temperature at most 2. Its relaxation rate is at most 0.23 + 0.8 × 0.15 + 0.12 × 2 = 0.59 per hour. The short step in the matched comparison is eight minutes, so kx is below 0.079. No storm records are needed for this bound.

If the shorter step saturates, both rime shifts can vanish even with distinct initial heats in the two rows. In an algebraic control take x = 1, y = 2, c = b = k = d = 1, ignoring the generator's rate and duration ranges. From initial heats 3/2 and 7/2 the terminal thicknesses are (7/4, 3/4) for x then y and (3/2, 1/2) for y then x. All rime readings equal one. The thickness contrast is one either way, but the [smooth frost map](test_identity.py) gives different contrasts. These are two single mathematical steps, with no internal substeps.

A fixed site coordinate is insufficient to extend the result to a renderer with different gates for the two histories. Nor can a small residual be rounded to zero to invoke this claim. The [exact checks](test_reflection.py) verify the case boundaries, contrast implications and saturation counterexample on rational inputs. Run `python -B reachable/test_reflection.py` from the repository root.
