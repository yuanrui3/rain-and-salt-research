# A wet mask misses over half the stamp at every grid alignment

At ten seconds the [original grid](Clocks.md) retained 19/45 of the summed thickness change when scoring only sites wet with and without the stamp. How much did that conclusion depend on the grid?

**Across every translation of the one-centimetre grid, the retained fraction ranges from 52/165 to 8/17, about 31.52% to 47.06%.** Both extremes occur arbitrarily close to the original placement. At twelve seconds the shared wet set is empty for every translation, while 48 to 61 sites still differ. The exact site count is sensitive to placement, but the failure of the wet mask to certify recovery survives.

![The jointly wet sites retain 104 of 330 depth units on one grid and 176 of 374 on another.](stamp_shift.svg)

This retrospective calculation extends the [printed film rules](Plan.md) pointwise across the plane. Translate the 17 × 13 observation grid while keeping the stamp, initial water and wash boundary fixed. Keep each translation identical across branches and times. The ellipse always fits within the sampled patch. We only vary the origin within a grid cell. The [earlier registration test](../shift/Results.md) instead moved a bilinearly interpolated reference relative to fixed predictions. Here the branches remain registered and no material model is scored.

## Counting the effect

Let A, B, C and D count sites inside the closed ellipse 4x² + 9y² ≤ 144 in the four regions below. Coordinates are in centimetres. Film differences are in sixteenths of a millimetre.

| Region | Condition | Difference at 10 s | Difference at 12 s |
| --- | --- | ---: | ---: |
| A | x > 0, y ≥ 0 | 8 | 8 |
| B | x ≤ 0, y ≥ 0 | 4 | 2 |
| C | x > 0, y < 0 | 6 | 4 |
| D | x ≤ 0, y < 0 | 2 | 0 |

Only region A contributes to the shared wet sum at ten seconds. Outside the ellipse the branches agree. The retained fraction is 8A / (8A + 4B + 6C + 2D). It compares sums on the same grid, without renormalizing by the size of a wet set. At twelve seconds the number of affected sites is A + B + C. As an area check, the four quarter ellipses have equal area. Integrating the thickness differences continuously retains 8/20 = 40% at ten seconds and leaves an affected area of 18π cm² at twelve seconds. A ratio of integrals need not equal an average of ratios.

| Extremum | Grid translation in cm | A | B | C | D |
| --- | --- | ---: | ---: | ---: | ---: |
| 52/165 retained | (−1/128, −1/128) | 13 | 17 | 19 | 22 |
| 8/17 retained | (1/32, 0) | 22 | 19 | 16 | 13 |
| 48 sites at 12 s | (0, −1/64) | 13 | 17 | 18 | 22 |
| 61 sites at 12 s | (44/128, 41/128) | 21 | 20 | 20 | 17 |

## Why a tiny shift can have the full effect

The [figure](stamp_shift_figure.py) uses shifts (−e, −e) and (e, e³) in centimetres with e = 1/256. The same two counts persist for every 0 < e ≤ 1/256. At an integer site off the ellipse boundary, 4x² + 9y² differs from 144 by at least one. The shift changes that expression by at most 172e + 13e² < 1. Of the four boundary points, the first shift keeps (6, 0) and (0, 4) inside. The second keeps only (−6, 0). The signs of all shifted coordinates stay fixed within each family. In particular neither example requires any point to sit exactly on an axis or on the ellipse.

The jump of about 15.54 percentage points comes from point sampling across ideal discontinuities. A finite sensor footprint, a smooth water edge or a different spacing could change it. The calculation does not assert that moving a camera by that distance changes the underlying water.

## Certifying all translations

Write sites as (i + u, j + v) for integer i,j, with 0 < u ≤ 1 and 0 ≤ v < 1. This convention assigns axis points as in the table, with the origin in B. Whole-cell reindexing outside the ellipse cannot alter either statistic. Within any rectangular cell of translations, the absolute value of each coordinate varies monotonically. Its corner extrema bound each site's inclusion. Applying independent count bounds to the two formulas certifies most cells.

The [adaptive search](stamp_shift.py) subdivides only cells that might improve a bound. The [independent proof](test_stamp_shift.py) instead checks all 4,096 cells of a 64 × 64 partition directly. Only four need joint checks. Here (a,b) denotes the cell (a/64, (a+1)/64] × [b/64, (b+1)/64). The lattice indices below precede translation.

* At (0,0) at least one of (−6,0) and (0,−4) lies inside. At (63,63) at least one of (−1,3) and (5,−1) does. For each pair the sum of the two ellipse tests, each with 144 subtracted, is convex and nonpositive at all four cell corners. Both cannot be positive inside.
* At (61,63), membership of (3,−4) implies membership of (3,2). At (63,62), membership of (−5,2) implies membership of (3,2). The differences of the ellipse tests are affine, so checking the corners suffices.

Both proofs exclude tangencies attained only at an excluded corner and then enumerate the remaining possible memberships. The independent check also evaluates the two branches tick by tick during drying at the four witnesses and at the original placement. It uses no private observations.

## What follows for analytic roughness?

A further implication uses the [existing roughness inequality](RoughnessBound.md). At twelve seconds every omitted site is dry with roughness 0.09. The minimum stamped depth at an affected site is 1/8 mm. The analytic roughness increase is at least 0.276 × 1/8 = 0.0345 there. Thus all 48 to 61 effects survive nearest-level storage with four or more bits on [0,1]. For five bits and above the step is at most 1/31, smaller than 0.0345. At four bits the dry value rounds to code 1 and even 0.1245 rounds to code 2. This uses fixed endpoints, with no filtering.

The all-site mean also has a lower bound. Every quarter contains at least the 13 positive integer pairs satisfying 4x² + 9y² ≤ 144, reflected and shifted toward the origin as necessary. At least 48 sites remain affected. Assigning the 9 sites beyond three groups of 13 the smallest positive depth gives at least 200 sixteenths of a millimetre summed over the patch. The mean analytic roughness change is therefore at least 0.276 × 200 / (16 × 221), greater than 0.0156.

With eight bits the respective minimum code increases in A, B and C are 35, 9 and 18 relative to dry code 23. This guarantees a summed increase of at least 887 code units. These are conservative consequences of the thickness bounds. They give neither a measured normal difference nor a claim about neural predictions, final pixels or human visibility.
