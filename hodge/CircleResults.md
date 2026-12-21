# The simplest bound settled the overall sign

**The primary hypothesis failed.** We asked whether imposing unit length on the surface normals would establish an improvement that two simpler bounds missed. All three already established it. At the same time, the strongest bound could not settle the sign at any of the 30 individually ambiguous sites in the primary comparison.

[Protocol before calculating the bounds](https://github.com/yuanrui3/rain-and-salt-research/blob/e5b21355c6fcd34fb13fb5cc3563b8a4d996c2a9/hodge/CirclePlan.md) · [All 96 comparisons](circle.txt) · [Independent computation](circle_verify.py)

## What made the field easier than its individual sites?

We revisited the [known synthetic stamp](PoleResults.md) at eight seconds with the analytic material, Commit and the Early recording schedule. Restoring both endpoints at the 72 sites where both normals were originally vertical removes the entire local error in the stamp response. In units of mean squared error multiplied by a million, this known contribution was −0.82785. Even the most pessimistic contribution allowed by the pooled bound for the other sites was only +0.19173. The total upper bound remained negative.

For the 30 sites with just one original vertical normal, the full circle of possible error directions left every sign unresolved. The original observations show 16 improvements and 14 reversals. All these circles lay above the horizon. The [lower-bound argument](ErrorCircle.md) explains why the circle alone cannot prove harm in this case.

The measured field-wide change was −0.84634 in the same scaled units. Keeping each error length at its own site tightened the upper bound from −0.63611 to −0.68873. Imposing the unit sphere tightened it again to −0.68876. The second tightening was too small to change the decision. A [constructed example](CircleGain.md) gives a different outcome and a sharp bound on the possible tightening near the pole.

## Reading the tables

We subtract raw from corrected mean squared error in the signed stamp response. All numeric error columns are multiplied by 1,000,000. Negative values favor correction. Each bound is an upper limit, so a sufficiently negative bound establishes an improvement without revealing its exact size.

- Pooled uses the total squared error on the unknown sides of the single flags.
- Lengths also knows which length belongs at each site.
- Circle adds the unit-normal constraint. The last column counts single flags where this bound establishes local improvement.

These are offline comparisons with additional information about the original normals. The compressed game display would not ordinarily have these error lengths. The observed outcomes were known before the bounds were calculated.

| Early material | Rule | Pooled | Lengths | Circle | Observed | Local improvements certified |
|---|---|---:|---:|---:|---:|---:|
| analytic | Independent | -5.7814 | -6.1591 | -6.1594 | -7.3125 | 1/30 |
| analytic | Commit | -0.63611 | -0.68873 | -0.68876 | -0.84634 | 0/30 |
| analytic | Preview | -1.536 | -1.6262 | -1.6262 | -1.9309 | 0/30 |
| analytic | Clear | -0.63611 | -0.68873 | -0.68876 | -0.84634 | 0/30 |
| table | Independent | -5.6308 | -5.9434 | -5.9435 | -7.2686 | 1/30 |
| table | Commit | -0.61476 | -0.66221 | -0.66223 | -0.8338 | 2/30 |
| table | Preview | -1.2643 | -1.3318 | -1.3319 | -1.728 | 1/30 |
| table | Clear | -0.61476 | -0.66221 | -0.66223 | -0.8338 | 2/30 |
| neural | Independent | -5.3357 | -5.717 | -5.7173 | -7.327 | 1/30 |
| neural | Commit | -0.57866 | -0.65083 | -0.65085 | -0.81445 | 0/30 |
| neural | Preview | -1.5729 | -1.6364 | -1.6364 | -2.0052 | 0/30 |
| neural | Clear | -0.57866 | -0.65083 | -0.65085 | -0.81445 | 0/30 |

| Late material | Rule | Pooled | Lengths | Circle | Observed | Local improvements certified |
|---|---|---:|---:|---:|---:|---:|
| analytic | Independent | -5.7814 | -6.1591 | -6.1594 | -7.3125 | 1/30 |
| analytic | Commit | -0.0059405 | -0.006291 | -0.0062913 | -0.0080776 | 0/30 |
| analytic | Preview | -1.536 | -1.6262 | -1.6262 | -1.9309 | 0/30 |
| analytic | Clear | -0.0059405 | -0.006291 | -0.0062913 | -0.0080776 | 0/30 |
| table | Independent | -5.6308 | -5.9434 | -5.9435 | -7.2686 | 1/30 |
| table | Commit | -0.0092546 | -0.0095729 | -0.0095732 | -0.011646 | 3/30 |
| table | Preview | -1.2643 | -1.3318 | -1.3319 | -1.728 | 1/30 |
| table | Clear | -0.0092546 | -0.0095729 | -0.0095732 | -0.011646 | 3/30 |
| neural | Independent | -5.3357 | -5.717 | -5.7173 | -7.327 | 1/30 |
| neural | Commit | -0.0060953 | -0.0067929 | -0.0067932 | -0.009709 | 1/30 |
| neural | Preview | -1.5729 | -1.6364 | -1.6364 | -2.0052 | 0/30 |
| neural | Clear | -0.0060953 | -0.0067929 | -0.0067932 | -0.009709 | 1/30 |

At two seconds all 24 comparisons tied. At three and seven seconds Pooled established improvement in all 12 comparisons at each time. It did the same for all 24 at eight seconds. At fourteen seconds 12 improved and 12 tied. In total Pooled established all 60 improvements, and all 36 ties remained uncertified. These are repeated views of one trajectory. The counts cannot estimate performance on other surfaces.

## Reproduction

Run `python hodge/circle_score.py`, `python hodge/circle_verify.py` and `python hodge/circle_table.py` from the repository root. The verifier reconstructs the original stream, builds flags by direct comparisons, rotates candidate normals to the extremes using 56-digit decimal arithmetic and checks every classification. Its input normals come from a separate floating-point decoder. Numerical checks use the protocol tolerances.

After material, rule, schedule and time, the archive records the single-flag count, numbers proving improvement or harm, unresolved count and number reaching the horizon. Next come K, E and R from the protocol, Pooled, Lengths, Circle lower and upper bounds, and the observed change, all unscaled. The final fields identify the simplest sufficient bound and 221 site labels. A dot indicates no single flag. I, H and U denote improvement, harm and unresolved. Lowercase would indicate a circle reaching or crossing the horizon. None did.
