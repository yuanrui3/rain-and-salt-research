# Comparing two predictions under the same registration uncertainty

## What changes when a site is hard to locate?

A forecast predicts how a particular surface patch will change. A later measurement may belong to either of two nearby patches. The [snow example](../interaction/Cores.md) shows why a preserved mean gives little assurance about local changes. Here the question is whether every allowed assignment ranks two forecasts the same way.

[Hall and Fienberg, §5](https://www.cs.cmu.edu/~rjhall/linkage.pdf#page=10) consider extrema of statistics over uncertain links between records. [Maia Polo et al., §4.3 and Appendix E](https://papers.neurips.cc/paper_files/paper/2024/file/f4c6bec746b0aeca8c2cd15096f1ad1f-Paper-Conference.pdf) use performance bounds to select models with incomplete label information. In imaging, [ESA's PROBA-V scoring rule](https://kelvins.esa.int/proba-v-super-resolution/scoring/) allows a submitted image to align to a nearby crop. For the present question the registration belongs to the reference instrument. Both forecasts must face the same correspondence.

This is an application of [linear assignment](https://doi.org/10.1002/nav.3800020109). We claim no new assignment algorithm or statistical confidence level. The additional check is whether the match shares both the reference sites across methods and a single permitted pose across the image.

## Target

Fix the eligible sites before viewing predictions or radiance. Let x be the early readings, y the late readings, and A and B two vectors of predicted changes at the early sites. Each allowed edge i to j carries

    d = y[j] − x[i]
    a = |A[i] − d|
    b = |B[i] − d|
    cost = a − b.

For each permitted pose, minimize and maximize total cost over complete one-to-one assignments using only its allowed edges. Divide by the common site count. Take the smallest lower and largest upper endpoint among feasible poses. Each objective sums exactly the paired difference in absolute errors. Thus the two bounds are attainable for the specified discrete assignments. Intermediate values need not be attainable.

An upper bound below zero favours A throughout. A lower bound above zero favours B throughout. Report identical zero endpoints as a tie, a single zero endpoint as a possible tie, and strict signs on opposite sides as a possible reversal. Report infeasible poses, and withhold the comparison when no pose permits a complete match. Never drop sites to repair a failed match.

Compare two relaxations. First subtract separate extrema to give [min a − max b, max a − min b] using mean losses over valid assignments. Second optimize the paired cost using the union of all pose edges. Both intervals must contain the paired interval. Report a relaxation that is feasible when all individual poses fail, as a separate outcome.

## Fixed fixtures before scoring

Use integer values in arbitrary units. Unless specified x is zero. Each entry in a pose list gives the allowed late indices in order of early sites, starting at zero. For example 01 allows either 0 or 1. The two pose examples are abstract correspondence sets. They make no claim about the recovered pose of a real camera.

| Case | x | y | A | B | Poses |
|---|---|---|---|---|---|
| Anchor | 2,1 | 4,2 | 2,1 | 1,2 | 0 1 |
| Contested sample | 0,0,0 | 1,3,7 | 1,1,7 | 3,1,7 | 01 0 12 |
| No complete match | 0,0,0 | 1,3,7 | 1,1,7 | 3,1,7 | 0 0 12 |
| Independent bounds | 3,3 | 4,8 | 1,5 | 0,6 | 01 01 |
| Tied | 0,0 | 2,2 | 1,3 | 3,1 | 01 01 |
| Endpoint check | 0,0 | 0,2 | 0,1 | 0,3 | 01 01 |
| Reversal | 0,0 | 0,4 | 0,4 | 4,0 | 01 01 |
| Coupled pose | 0,0,0,0,0 | 0,4,4,0,0 | 0,4,0,4,0 | 4,0,4,0,2 | 0 1 2 3 4 or 1 0 3 2 4 |
| Disconnected | 0,0,0,0,0 | 0,4,4,0,0 | 0,4,0,4,0 | 4,0,4,0,2 | 01 01 23 23 4 |
| Incompatible poses | 0,0 | 0,2 | 0,2 | 2,0 | 0 0 or 1 1 |
| One viable pose | 0,0 | 0,2 | 0,2 | 2,0 | 0 0 or 1 0 |

## Checks and interpretation

Use exact rational averages. Verify a subset dynamic program against direct permutation enumeration of both losses. Check infeasibility, endpoint witnesses, containment of the paired interval, negation on exchanging A and B, invariance to reversing early and late numbering separately, and invariance to adding the same constant to x and y. Report every case including unchanged rankings. If neither relaxation can erase a strict ordering on these fixtures, report that negative result. These constructed cases cannot measure how often ambiguity matters in real captures.

The [existing visibility validator](README.md) checks a fixed state under camera or material changes. Run it separately within each branch. Its IDs remain authoritative when known. A later observation test would also need independently calibrated registration uncertainty, a complete common support mask, depth and occlusion checks and a measured signal. An edge union can combine contradictory camera poses. Even a pose-specific graph is only an outer approximation if further geometric dependencies were omitted. This audit cannot cure uncalibrated measurements, selection on brightness or changing visibility.
