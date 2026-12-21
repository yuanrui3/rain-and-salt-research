# Changing light direction from site to site could reverse all four rankings

With eight-bit frost on all 164 pairs, the higher training weight increased drift under every single shared high lamp. With a different high direction allowed at each of the 16 sites, we found a lighting pattern that made drift decrease. The reversal was small. The largest possible increase was more than 15,000 times the largest possible decrease in mean squared response.

At each registered site we allowed one unit light anywhere within 45° of vertical. A site's direction stayed fixed across both predictors, all 164 storms, both weather orders and both update schedules. All sites retained their reference ice coverage. This is a retrospective test of a synthetic training sample.

![Lamp directions and signed contributions at the sixteen primary comparison sites](local.svg)

## From two directions to a continuous range

In the [two-light comparison](AssignmentResults.md), every assignment of the two fixed directions preserved its case's ranking. The [continuous test](LocalCapPlan.md) gives the same sites a larger choice of directions. The observable remains the change across update schedules in the wet-first minus dry-first diffuse response. We average its square over sites and pairs and subtract the lower training weight's score from the higher one's.

These are intervals for extrema, in units of 10⁻¹² squared lamp response. Each minimum lies in the first interval and each maximum lies in the second. Both intervals include both reconstruction paths and the rounding allowance. The printed limits round outward.

| Frost | Pairs | Minimum interval | Maximum interval | Decision |
|---|---|---|---|---|
| Eight-bit | All | [−0.140444729, −0.140444725] | [2135.237028101, 2135.237028106] | mixed |
| Eight-bit | Omit 30 | [−0.141306353, −0.141306349] | [2148.336641771, 2148.336641775] | mixed |
| Continuous | All | [−0.001762641, −0.001762639] | [108.871394212, 108.871394214] | mixed |
| Continuous | Omit 30 | [−23.007211941, −23.007211939] | [4.332263193, 4.332263194] | mixed |

Both signs were attainable in all four comparisons. The first three had a strictly positive gap for every [common high lamp](FixedResults.md). The fourth already admitted both signs under a common lamp. Independent directions therefore changed the qualitative conclusion in three cases. This comparison establishes existence, not how often any field occurs outdoors.

## How to read the evidence

For each site and each sign we checked a [matrix bound](LocalGeometry.md) that holds simultaneously for every admissible light. The lower bound on the minimum and upper bound on the maximum follow by averaging those inequalities. For the other two bounds we used explicit fields of sixteen directions. We tried the two proposed fields for each extremum on both paths and kept the one with the tighter worst-path bound. This choice determines the displayed field, not the admissible set.

A positive decision means more drift at the higher weight throughout the allowed set. A negative decision means less throughout. Mixed requires two explicit fields with opposite signs on both paths. Neither the sign nor the size of the interval measures visibility. We did not model specular reflection, shadows or spatial constraints such as a continuous canopy. The results concern unit-intensity diffuse light in one surface frame.

## Reproduction

The [certificate archive](local.txt) contains the six independent matrix entries in xx, xy, yy, xz, yz, zz order, followed by each sign's multiplier, lower bound and two rational light slopes at every site on each path. A bound line records the sign, selected field index and interval for the minimum of the signed score. Negate and reverse the negative-sign interval for the maximum.

An [independent verifier](local_verify.py) checks the inequalities by exact symmetric elimination. The [replay](local_replay.py) recomputes the site matrices from the registered fields. It checks the earlier fixed-light matrix and both site projections, then recomputes the chosen fields directly from the four cell responses at 60 decimal digits. Each arm, site and path must agree within 10⁻¹⁹ in mean square.

Run these commands from the repository root. The last command proposes fresh certificates. Numerical eigenvectors can differ across systems, so the reproduction uses the published rational witnesses.

```sh
python -B normal-geometry/local_verify.py
python -B normal-geometry/local_replay.py
python -B normal-geometry/local_table.py
python -B normal-geometry/local_figure.py | cmp - normal-geometry/local.svg
python -B normal-geometry/local_score.py
```
