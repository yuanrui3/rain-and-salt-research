# Where could a change of site defeat a lighting test?

## Freeze before calculation

The [two-visit example](TwoVisits.md) and [three-visit example](ThreeVisits.md) use invented rays. This follow-up uses the **same six specification points** as the [earlier span audit](Geometry.md). The earlier results are known. Publish this plan before evaluating any new quantity on those points. Reuse the pinned archive and double parser from [the original design](Plan.md) with the same lamp IDs. No camera choice, photographs, fitted data, normal estimates, test groups or sample metadata. Report aggregates only. Use only licensed metadata under the existing conditions or keep that part pending.

Does every site in a small ball around the specification origin retain a sufficient geometric condition for identifiability? The primary test uses all six lamps and radius 1% of the nearest lamp distance. Repeat at the origin and 5%. Treat four-lamp geometry for three visits as a separate diagnostic. Using all six leaves no lamp out, so it cannot certify a prediction on an unseen lamp. The four-lamp checks have two unused directions and make no use of their intensities. Neither design assumes the real surface lies in the ball.

## Six lamps, two visits

For lamp position pᵢ and site s put qᵢ = pᵢ − s. Let D(s) be the determinant with rows

    (x², y², z², xy, xz, yz),    (x,y,z) = qᵢ.

A nonzero value suffices for any two independent scaled normals with strictly positive diffuse readings, unknown stable lamp strengths and fixed directions between visits. A zero value removes the uniform certificate. The pair-specific rank may still suffice. No measurement noise tolerance follows from a nonzero determinant.

For six points in linear general position the zero set has a classical description as the Weddle surface. See [Chiantini et al., Weddle schemes](https://arxiv.org/abs/2606.25060). Test general position by all 15 four-point affine determinants. The direct test of D remains meaningful even when this condition fails.

### A quartic in the site coordinates

Take ten homogeneous quadratic monomials in the order x², y², z², xy, xz, yz, xw, yw, zw, w². Form a ten-by-ten matrix. Its first six rows evaluate the monomials at (pᵢ,1). Its last four rows are their partial derivatives in x,y,z,w at (s,1). Its determinant equals 2 D(s). Translate the first three coordinates by −s w. The monomial change has determinant one and the gradient row transformation also has determinant one. In the translated frame the last four rows have a zero block followed by diag(1,1,1,2). Expanding there gives the identity. In the original matrix only four rows depend on the site and each is affine. Hence the total degree is at most four.

### Decision rule

Interpret parsed binary coordinates as exact rationals. Recover coefficients by interpolation on the total-degree-four integer simplex using direct six-by-six determinants. Independently expand the ten-by-ten determinant along its last four rows and compare every coefficient, including zeros. No rescaling per site. Let r² be the least squared lamp distance, R = e r and e in {0,1/100,1/20}. For each degree j from 1 through 4 take Bⱼ as the sum of absolute monomial coefficients of degree j. Certify uniform nonvanishing if

    |D(0)| > B₁ R + B₂ R² + B₃ R³ + B₄ R⁴.

Use an exact comparison by moving the even terms to the left, requiring a positive remainder and comparing its square with R² (B₁+B₃ R²)². This also covers radius zero. If inconclusive, test the center and the six signed coordinate-axis endpoints of the ball for exact zeros or opposite signs using the same rational-plus-radical arithmetic. A zero or sign bracket proves a degeneracy somewhere in the ball. Otherwise report unresolved. A failed bound alone is never a witness. Report all three decisions and general-position count. No adaptive directions, higher resolution or extra radii.

## Four lamps, three visits

For each of the 15 quartets use its own nearest lamp to set the radius. The geometric condition is that every triple of rays is independent. For each triple the determinant of its three differences from s is affine in s. The nearest zero is the distance from the origin to the plane of the three lamps. For collinear lamps take zero. Compare squared distances exactly with R², counting equality as a failure. Independently compute the same distance from the determinant at zero and its three first differences. Report the count of passing quartets at each radius. Treat each quartet equally. Do not select a preferred one. The third surface state must still supply an independent direction.

## Verification and interpretation

Use synthetic cases before any metadata replay. Check the two-visit conic, replacement of a ray by an axial direction, coplanar lamps, a zero on the ball boundary, opposite signs and an inconclusive bound. Check parity under lamp swaps, scaling and signed permutations of axes. For the specification, require exact agreement of both coefficient paths and both plane calculations before interpretation. Preserve every disagreement or failure. A positive primary result requires uniform certification at 1%. A witnessed degeneracy refutes uniform nonvanishing there. Unresolved is a separate outcome. No conclusion about real calibration, active lamps, material recovery or visibility is licensed by these calculations.

The initial [integer check](site_identity.py) verifies the translated determinant identity, row parity, scaling and a signed permutation on constructed positions. Run `python staf/site_identity.py` from the repository root. This check alone does not implement the metadata comparison.

## Reproduction and a boundary example

Run `python staf/test_site_quartic.py` for the [interpolation](site_quartic.py), independent [gradient expansion](site_audit.py) and plane checks. Run `python staf/site_replay.py` for the aggregate format. Both commands use only invented points. With an authorized copy of the same pinned specification, the optional command `python staf/site_replay.py --source < specification.zip` reads the file in memory and prints aggregate diagnostics. No photographs or recovered positions are needed in the output.

A synthetic fixture illustrates a limitation of the axis test. Take (100,0,1), (0,100,1), (−100,0,1), (0,0,100), (0,−101,3) and (100,34,4). The nearest lamp is 100 units from the center. At radius one, the test finds a zero at (0,0,1). At radius five, the absolute coefficient bound fails and all six axis endpoints have the center's sign. The axis test in isolation therefore returns unresolved, although the smaller ball's witness still lies inside the larger ball. Keep each radius's original decision and report any implication by containment separately. The quartet counts for this fixture are 9, 6 and 2. The three lamps in the plane z = 1 supply an exact boundary check.
