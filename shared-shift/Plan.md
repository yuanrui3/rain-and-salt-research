# Can one alignment make the same material win across both channels and times?

The [earlier registration audit](../shift/Results.md) varied a shared translation continuously and bounded each score difference separately. At eight seconds, offsets up to 2.5 mm per axis permitted either ranking of the fitted table and network for roughness and for shading normals. A shift favouring one model on roughness could favour the other on normals. It could also reverse its effect as the mark dries.

This retrospective study asks how much of the **same translation square** favours the same material throughout. The earlier marginal bounds, original fields and reference arithmetic checks are known. Publish this design and synthetic tests before calculating any joint areas. Preserve the original histories, fits and controls. No new training, unseen storms or physical measurements enter this comparison.

## One offset, four decisions

Reuse the [contact replay](../contact/Plan.md) and the [registration audit's scoring rule](../shift/Plan.md). Fix a single translation for all 165 interior sites, stamped and unstamped branches, channels, methods and times. The two active times are eight and twelve seconds. The synthetic film is still present in some locations in both branches at eight seconds. By twelve seconds there is no location with film in both branches.

Use the original 10 mm square grid and the reference translation square [−2.5, 2.5] mm per axis. Bilinearly interpolate the stored scalar and vector components separately on each branch without normalizing. Evaluate the signed stamped minus unstamped change, including fully clear sites. Hold predictions fixed. Take the neural material's mean squared error minus that of the fitted table. Negative favours the network. Positive favours the table. Test roughness and the three-vector normal separately, without weighting one against the other.

The **primary quantity** is the fraction of the square where the network has strictly lower error on both channels at both times. Report the converse and all 16 strict patterns, ordered by roughness then normal at eight seconds, then roughness and normal at twelve seconds. Also report both two-channel projections, all four marginal area intervals, and the exact ordering at zero translation. Do not multiply marginal fractions. No distribution of camera errors is assumed. An area fraction is a geometric sensitivity measure.

As controls require both materials to beat the zero-response prediction on both channels throughout this square at each active time, in agreement with the earlier results. Require exact ties everywhere at two seconds before contact, fourteen seconds after removal and sixteen seconds after record eviction. Stop if these controls, the earlier bounds or the independent checks fail. Do not alter the radius or choose a different active time.

## Enclosing areas

Registration has long been a concern for [change detection](https://ntrs.nasa.gov/citations/19930035733). We adapt the idea of inner and outer box covers from [Jaulin and Walter, 1993](https://webperso.ensta.fr/jaulin/paper_automatica93.pdf). The contribution here is the paired material comparison. We make no priority claim about box subdivision.

For predictions p and q and a common reference change z, the difference of squared errors is ‖p‖² − ‖q‖² − 2(p−q)·z. Each score difference is therefore bilinear in translation within each quadrant. Reconstruct the four corner values of each quadrant exactly from the stored binary fields. The sign at all four corners need not agree. In that case, treating the corners as the only candidate registrations can miss a joint win in the interior.

Divide a square into four equal children whenever a sign remains uncertain. Start with one square per quadrant and stop after **12 rounds of halving** (4,096 cells along each side of a quadrant). All four bilinear weights are positive in an open cell. Thus nonnegative corners with at least one positive corner certify a strict positive sign throughout that open cell. Apply the corresponding rule to negative signs. Four zero corners certify an entire tied cell. Opposite signs leave the field unresolved. Ignore cell edges for area only. Separate zero-offset and control checks still include their boundaries.

For every sign pattern, sum the area of cells certifying it to obtain a lower bound. For the upper bound include every cell consistent with the requested signs, allowing each unresolved field either sign. A tied field cannot count as a strict win. Project the partial patterns before adding area for a subset of channels. Report integer counts with denominator 4 × 4¹², including unresolved and tied area. Upper bounds can overlap.

A positive lower bound proves that the joint win occurs over positive area. A zero upper bound excludes even a single strict win by continuity on a square of positive width. If zero lies at the bottom of a nontrivial interval, report the question as unresolved. Do not infer anything about isolated ties from a zero area.

## Independent verification

Use the original integer loss differences at whole-cell shifts and exact interpolation on each quadrant. Independently reconstruct each corner by moving the reference components first and then subtracting squared errors. Require equality at every corner and agreement with the published shared-translation extrema. Compare channels on the same orientation and physical scale.

Check the recursive calculation by a separate vertical sweep. For a fixed vertical grid line each score is linear in the vertical coordinate. Its sign changes only at a root, or is zero throughout the line. For a strip between adjacent lines, split its rows wherever the sign at either end of a cell could change. Directly count the resulting runs of cells with their full partial sign patterns. Require identical counts for all patterns. Check nesting at depths 8 and 12. Retain both levels even if the intervals remain wide.

Run [synthetic tests](test_area.py) of the [area routines](area.py) with `python -B shared-shift/test_area.py`. These include opposing preferences that cannot coexist, an interior joint win missed by all corners, exact ties, diagonal boundaries and a saddle. The calculation addresses a shared translation of this constructed reference. It cannot establish camera accuracy, performance on real contact, perceptual superiority or stability under a changing camera pose.
