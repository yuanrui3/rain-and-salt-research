# All five light directions change when one site moves

## Follow-up fixed after seeing the first bounds

The [original chord bound](Geometry.md) treated the directions as if each could move independently. At 1% it certified two of six exclusions. At 5% it certified none. Keep those results. This follow-up exploits the common displacement of a single registered site. Use the same specification, parser, six exclusions, radii, numerical threshold and no sample observations. Use both bounds independently, without tuning the radii or selecting a camera.

## Derivation

Use the retained lamps only. Write their positions as rᵢ lᵢ with unit directions lᵢ at the origin. Let r be the smallest rᵢ. Write the site as r z where ‖z‖ ≤ e < 1. Put ρᵢ = r/rᵢ, gᵢ = ‖lᵢ − ρᵢ z‖, L₀ the matrix of lᵢ rows and Q the centering projection. Write H for the unit half vectors at the displaced site and B for the diagonal of their lengths before normalization, under any common unit view v where those sums are nonzero. Then

    Q diag(g) B H = Q L₀ − (Q ρ) zᵀ + (Q g) vᵀ.

Each gᵢ equals 1 − ρᵢ lᵢ · z + ηᵢ. Rationalizing the difference gives

    ηᵢ = ρᵢ² (‖z‖² − (lᵢ · z)²) / (gᵢ + 1 − ρᵢ lᵢ · z).

Thus each remainder lies in [0, e² / (2(1−e))]. Centering annihilates the midpoint of this interval, so ‖Q η‖ ≤ √5 e² / (4(1−e)). The other two perturbations have total operator norm at most e times the sum of ‖Q ρ‖ and ‖Q diag(ρ) L₀‖. Define

    b = e (‖Q ρ‖ + ‖Q diag(ρ) L₀‖) + √5 e² / (4(1−e)).

The diagonal entries of diag(g) B are at most 2(1+e). By the triangle inequality applied to every unit input, the smallest singular value of H is at least

    max(0, σ_min(Q L₀) − b) / (2(1+e)).

## Checks and reporting

Report old and new lower bounds side by side for all six folds at all three radii. Count positive bounds above 1e-10 and report losses, ties and gains. Verify the zero-displacement equality with the earlier bound and reproduce all earlier source values. Check the centered scaled matrix identity, the remainder formula, the perturbation bound, and the final inequality directly on invented layouts with unequal distances, near-opposite rays, multiple length units and degenerate circles. Independently rebuild the two new norms using pairwise differences and eigenvalues. If any check fails, withhold interpretation. This exploratory comparison concerns the strength of a sufficient condition. Neither bound locates a sample or scores a material.
