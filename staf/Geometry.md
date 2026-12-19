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

## What remains uncertain

A linear span check concerns geometry alone. The [tilt example](../relighting/README.md) motivates checking for an invisible component. Shadowing, unknown gain or a broad lobe can still erase an intensity difference. The guide flags normalization concerns. We have neither validated all five measurements per fold nor identified the rock calibration or evaluated its images. No claim about recoverable roughness, physical illumination accuracy or generalization follows.

## Reproduction

Run `python staf/light_check.py` for invented configurations. These include a small circle where the light directions span three dimensions but a specific view puts every half vector in a plane, and cases near opposite rays. The script checks the singular values against a second calculation using pairwise differences.

For research use under [Columbia’s terms](https://www.cs.columbia.edu/CAVE/databases/staf/download.php), run `python staf/light_check.py --source < README.zip` with the original Dome Specification. The reader checks the digest, opens only the six small lamp text records and parses the positions twice. No sample, camera matrix, software or fitted reflectance is required. The archive and source positions are excluded from this repository.
