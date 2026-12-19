# How much lighting geometry survives a missing lamp?

We checked the six documented lamp positions in the [Columbia dome specification](https://www.cs.columbia.edu/CAVE/databases/staf/STAF_doc.html). Each time we omitted one lamp and tested the other five. **At the coordinate origin, all six subsets span three dimensions even after forming half vectors with any common viewing direction for which they are defined.** The guarantee weakens away from the origin. We do not know the position of the drying rock within these test regions.

[Plan fixed before scoring](Plan.md) · [Aggregate results](geometry.txt) · [Bounds](geometry.py) · [Checks and optional replay](light_check.py)

## Results

Each entry below bounds the smallest singular value of a matrix with five unit half vectors as rows. Each radius is a fraction of the nearest retained lamp distance from the coordinate origin. A positive bound rules out all five half vectors lying in a plane through zero. A zero bound is inconclusive.

| Lamp omitted | Origin | Within 1% | Within 5% |
|---|---:|---:|---:|
| 53 | 0.008636 | 0 | 0 |
| 54 | 0.007577 | 0 | 0 |
| 80 | 0.011361 | 0.000180 | 0 |
| 83 | 0.011361 | 0.000180 | 0 |
| 106 | 0.007577 | 0 | 0 |
| 107 | 0.008636 | 0 | 0 |

The incident light directions themselves have full linear span at any finite site distinct from the lamps. Their smallest singular value has a lower bound above 0.021 throughout all six 5% regions. This stronger conclusion about incident light does not automatically extend to half vectors.

## Why the bound holds

Let Q subtract the mean row. It is an orthogonal projection and cannot increase a vector's length. Let P contain lamp positions, x be the site and D be diagonal with lamp distances from x. For the matrix of incident unit directions L we have

    D L = P − 1 xᵀ
    Q D L = Q P.

Applying both sides to any unit vector gives σ_min(L) ≥ σ_min(Q P) / maxᵢ Dᵢᵢ. The denominator is at most R + e r within the tested ball, where r and R are minimum and maximum retained lamp distances at the origin. The numerator is strictly positive in every fold.

Now form each unit half vector by normalizing the sum of a light direction and the unit direction toward the viewer v. Let H collect the rows and B be diagonal with the lengths before normalization. Exclude undefined sums. Then

    B H = L + 1 vᵀ
    Q B H = Q L.

Each B entry is at most two, so σ_min(H) ≥ σ_min(Q L) / 2. This argument covers every common v without picking a calibration. It requires the viewing direction to stay fixed across the five lights at that site.

Moving the site by at most e r turns each incident ray by at most asin(e), by the tangent from the lamp to the ball. Each unit vector changes by at most the chord d = 2 sin(asin(e)/2). The spectral norm of the centered change is at most its uncentered Frobenius norm, bounded by √5 d. Subtract this from the smallest singular value of centered directions at the origin, floor at zero and divide by two.

## A shared site gives a stronger guarantee

The [follow-up bound](SharedSite.md) uses the same displacement for every lamp, so the directions cannot move independently. At 1% the original bound was positive for two folds. The new bound was higher for all six, ranging from 0.004053 to 0.007516. Both calculations agreed at the origin and returned zero for all folds at 5%. The [full comparison](shared.txt) retains all exclusions. Run `python staf/shared_site.py` for invented layouts and append `--source < README.zip` for the original lamp specification. The latter checks the earlier source report before comparing bounds.

## Illumination can remove rows

As a separate check after the geometry study, take the six invented directions in [active.py](active.py), divided by 25, and view along positive z. In every five-lamp subset the positions have full affine span and the half vectors span three dimensions. Now let the measured intensity be max(0, l · g), where g is the surface normal scaled by a positive unknown reflectance. Away from the clipping threshold the derivative with respect to g is either the lamp direction or zero.

With the normal parallel to (−2, 10, 1), only lights 4 and 6 contribute. Removing either leaves one active row. Removing another leaves two. With the normal parallel to (1, 0, 1) all five retained rows contribute and the derivative has rank three. Both normals face the viewer. Run `python staf/active.py` for exact integer elimination. This example concerns a three-component diffuse response. A real material test also needs independently determined visibility and sensitivity relative to noise, with no exclusions based on withheld intensity.

## What remains uncertain

A linear span check concerns geometry alone. The [tilt example](../relighting/README.md) motivates checking for an invisible component. Shadowing, unknown gain or a broad lobe can still erase an intensity difference. The guide flags normalization concerns. We have neither validated all five measurements per fold nor identified the rock calibration or evaluated its images. No claim about recoverable roughness, physical illumination accuracy or generalization follows.

## Reproduction

Run `python staf/light_check.py` for invented configurations. These include a small circle where the light directions span three dimensions but a specific view puts every half vector in a plane, and cases near opposite rays. The script checks the singular values against a second calculation using pairwise differences.

For research use under [Columbia’s terms](https://www.cs.columbia.edu/CAVE/databases/staf/download.php), run `python staf/light_check.py --source < README.zip` with the original Dome Specification. The reader checks the digest, opens only the six small lamp text records and parses the positions twice. No sample, camera matrix, software or fitted reflectance is required. The archive and source positions are excluded from this repository.
