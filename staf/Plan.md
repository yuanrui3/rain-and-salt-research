# Can the light layout rule out one geometric ambiguity?

## Scope fixed before evaluating coordinates

The [directory check](README.md) did not identify a unique camera calibration. The archived guide, README/readme.txt in the [dome specification](https://www.cs.columbia.edu/CAVE/databases/staf/STAF_doc.html), gives no explicit match for rock or tvBTF20. It also warns about normalization for some lamp positions. We have inspected the field layout of one lamp and one camera record with numbers masked. This is an exploratory geometry check. No positions, images, fitted arrays, sample metadata or model outcomes were used to choose the calculations.

## Inputs and exclusions

Read only the six released lamp positions in the specification pinned by the directory check. Use light IDs 53, 54, 80, 83, 106 and 107. Interpret center_of_projection as a point in a common Euclidean frame. Verify the field shape independently and reject duplicates, nonfinite coordinates, coincident points or a lamp at the origin. Do not execute or extract archived software. Publish aggregate diagnostics only. The online archive is optional for reproduction. The standard offline tests use invented configurations.

Leave each light out in turn. Compute geometry on the other five. For each fold use the smallest and largest of those five distances from the coordinate origin as radii r and R. Test source positions as given. No fitting, alignment to the sample, selection of a camera or removal of other lights. Do not use the excluded light to set a radius.

## Quantities

Let P have the five lamp positions as rows. Centering subtracts the mean row. Report the smallest singular value of centered P divided by R. If positive, the five locations have full affine span. From any site other than a lamp, the directions then have full linear span. This statement concerns the ideal point geometry only.

At the origin let L contain the five unit directions toward those lamps. Report the smallest singular value s of centered L. Consider all unit camera rays v such that the half vectors are defined. For each lamp the half vector is the normalized sum of the viewing and lighting directions. If centered L has full column rank, the half vectors have full linear span for every such ray.

Report a conservative lower bound on the smallest singular value of the half-vector matrix for any site at distance at most e r from the origin. Use e = 0, 0.01 and 0.05. These radii are sensitivity probes, without claiming the rock lies in any of them. Each light direction turns by at most asin(e), so its Euclidean change is at most d = 2 sin(asin(e)/2). Subtract sqrt(5) d from s, clamp at zero and divide by two. For raw light directions at those sites also report the lower bound from centered P, dividing its smallest singular value by R + e r.

Call a bound positive only above 1e-10. Report all six exclusions, including failures. A zero bound leaves the question open. Full linear span precludes one exact coplanar reflection ambiguity. It cannot establish reliable inversion of intensities, roughness sensitivity, lamp validity, surface registration or the true camera pose.

## Independent checks

Check singular values by eigendecomposition of the equivalent pairwise difference Gram matrix. Verify unit invariance, rotation, translation of both site and lamps, permutations, coplanar and small-circle degeneracies, duplicate rejection and undefined half vectors. Test the inequalities on a deterministic grid of invented positions and viewing rays, including near-opposition. Check the real source through two parsers, without retaining source coordinates. Withhold interpretation on any discrepancy.
