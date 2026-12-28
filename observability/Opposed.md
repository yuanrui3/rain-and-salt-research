# What does the second camera add?

Two views can rule out an alignment error that explains either view alone. The benefit depends on how accurately we know the angle **between** the cameras.

Consider the [synthetic indentation](ContactProjection.md) at a slant distance of 1.5 m. The focal length is 1,920 pixels, the sine of the viewing angle from vertical is 0.6 and each reading can differ from its prediction by 1/16 pixel. The cameras look at the same point from opposite sides. The target moves by 0.161 pixels in opposite directions. A small sideways shift of a flat surface can mimic one of these movements, but the same shift moves both images in the same direction.

| What the flat explanation may adjust | Can it match the displaced scene within tolerance? |
|---|---|
| Lateral shift in each view separately | Yes |
| One lateral shift, vertical position fixed | No |
| One lateral shift and up to 25 µm of vertical shift | No |
| One lateral shift and up to 50 µm of vertical shift | Yes |
| Shared translation with 25 µm vertical allowance and opposite rotations of up to 1.83 arcseconds each | Yes |

All rows permit up to 1 mm of lateral translation. A match means there is at least one set of readings consistent with both explanations. The two explanations each get their own reading errors. The table describes a geometric possibility. No camera observed this displacement.

## Fixed angles

The [plan](OpposedPlan.md) combines three distances, two angles, four reading tolerances and four vertical allowances. In the [96 settings](opposed.txt), a single view separated the alternatives in 52. Repeating it with the same pose changed none of those decisions. Adding an opposed view with independently fitted translations also changed none. Requiring a single translation for both views separated **10 additional settings**. In the other 34, all four comparisons allowed a match. These are counts on a constructed grid. They give no probability of detection.

For view sign j, write the flat prediction at site X as

    u = f [c(X+q) + j s h] / [D − j s(X+q) + c h].

Here q and h are the horizontal and downward shifts, f is focal length in pixels, s and c are the sine and cosine and D is the slant distance. The displaced hypothesis uses q = 0 and h = 0 except at the target X = 0, where h = d = 0.209903 mm. At each point the predictions can differ by at most 2e for reading tolerance e. Multiplying by positive depth yields two linear constraints. The [solver](opposed.py) eliminates q and finds the feasible interval of h. A [separate check](test_opposed.py) clips the translation rectangle directly against viewing rays.

There is also a direct check for the opposed pair. Reverse the sign of the negative view's coordinate. Both targets must reach at least

    v = f s d / (D + c d) − 2e.

If v ≤ 0 the unshifted plane works. Otherwise the smaller of the two signed flat predictions cannot exceed its value at q = 0, since the signed predictions vary in opposite directions with q. The vertical allowance must therefore reach at least

    h* = D v / (f s − c v).

At 1.5 m in the example this is **47.120 µm** to three decimals. Equality at the exact bound counts as a match if the anchors fit. For anchor coordinate y = jX the signed increase at q = 0 is

    f (s D − y) h / [(D − s y)(D − s y + c h)].

This increases with positive h. Each endpoint occurs in a mirrored pair, so moving sideways cannot reduce both members' signed increases. At h* the larger endpoint increase bounds both interior increases on the tested grid, as checked in the calculation. If an endpoint exceeds 2e there is no solution. Otherwise q = 0 and h = h* give a witness.

## How much pointing error removes the gain?

After seeing the fixed-angle comparison we [selected only the ten additional separations](ToeAnglePlan.md). We allowed a rotation of equal magnitude and opposite sign about the two camera centers. Every feature in each view receives the same rotation. All ten settings then admit a flat explanation at a per-camera angle between **0.600544 and 15.540725 arcseconds**, depending on the setting. The [ten thresholds](toe-angle.txt) are rounded for display. This does not measure the error of any physical rig.

For vertical bound H, the weaker signed target in focal-length units starts at most at a = s H / (D + c H). Rotation by tangent t transforms a to (a + t)/(1 − at). This function increases with a and t over the allowed range. For b = v/f, reaching b requires

    t ≥ (b − a) / (1 + ab).

The [rotation check](toe_angle.py) attains this bound at q = 0 and h = H, including all three anchors in each view. Clipping the pose rectangle independently confirms overlap there and rejection one trillionth below in tangent units. At the 25 µm allowance in the example, the bound corresponds to 1.824983 arcseconds per camera.

For a capture intended to distinguish these two hypotheses, preserve independent checks of the relative camera angles and of the vertical alignment. A second picture alone supplies neither guarantee. All calculations assume an identifiable target attached to the surface, a single vertical section, fixed optics and no occlusion. They do not test visual tracking, shading, terrain recovery or a player's ability to see a mark.
