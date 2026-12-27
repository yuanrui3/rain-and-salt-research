# Five visible sites at every visit can still hide a difference

A six-site panel identified all 33 displacements when [one site was missing for the whole path](Passive.md). On the same synthetic surface, losing **site 4 at the start and site 0 at both later visits** makes displacements −15 and +7 indistinguishable. Both paths still supply 15 readings.

## Which readings disappear?

The starting depths are 128 and 127. A common past shift changes both depths. We then observe the start and two downward steps. Each reading is the difference between the two rounded roughness codes at one site. The columns below run in site order 0, 1, 4, 7, 11, 13 on surface 100.

| Offset | Past shift −15 | Past shift +7 | Only site that differs |
|---:|---|---|---:|
| 0 | 0 1 1 0 0 1 | 0 1 0 0 0 1 | 4 |
| −1 | 1 0 1 0 1 0 | 0 0 1 0 1 0 | 0 |
| −2 | 0 1 0 1 0 0 | 1 1 0 1 0 0 | 0 |

A fixed loss can hide the first distinction or the last two. A changing loss can hide all three. The decoder knows exactly which coordinates were lost. An unknown location or a wrong reading would be a different problem.

## What guarantees recovery?

Consider two candidate shifts. At each visit, list the selected sites where their readings differ. With a fixed loss, the union of the lists must contain at least two sites. With changing losses, **some single visit must contain two differing sites**. Otherwise an omission at each visit can hide every distinction. Apply this test to every pair of shifts.

The motion starts at zero, advances by at most one unit per tick and lasts at most 16 ticks. Each path reaching a span of two visits all offsets in at least one of {−2, −1, 0}, {−1, 0, 1} or {0, 1, 2}. All three sets are attainable. For the middle set, a walk can visit 0, −1, 0, 1. A repeated visit cannot improve the worst case because the same loss can recur. We checked all three sets. Omitting no site can only add information.

## Keeping the original panel

The smallest class count over allowed loss patterns gives the number of distinguishable shifts in the worst case, out of 33. Each row lists one witness in visit order. The same missing locations apply to both candidate shifts.

| Surface | Classes | Offsets | Missing sites | Indistinguishable shifts |
|---|---:|---|---|---|
| 100 | 32 | 0 −1 −2 | 4 0 0 | −15 and 7 |
| 101 | 23 | 0 −1 −2 | 13 13 13 | −15 and −9 |
| 102 | 27 | 0 −1 −2 | 7 7 7 | −15 and −1 |
| 103 | 25 | 0 1 2 | 4 4 4 | −15 and −9 |

## Choosing sites again on the same examples

We tested every subset of the 16 locations. The six-site columns count successful panels under each rule. The last three columns concern changing losses. The final row requires one choice of sites that works on every surface, with the surface identity known.

| Surface | Fixed loss, six sites | Changing loss, six sites | Minimum size | Sets at minimum | First set in index order |
|---|---:|---:|---:|---:|---|
| 100 | 9 | 3 | 6 | 3 | 4 5 8 10 13 15 |
| 101 | 39 | 4 | 6 | 4 | 2 4 6 8 9 11 |
| 102 | 48 | 10 | 6 | 10 | 0 2 3 11 12 13 |
| 103 | 0 | 0 | 7 | 41 | 0 1 3 4 5 13 15 |
| All | 0 | 0 | 9 | 111 | 0 1 2 3 4 5 9 13 15 |

Across all four phases, the minimum increased from [eight sites with a fixed loss](PanelTransfer.md) to nine. These counts concern exact synthetic contrasts and known paths. When the [surface label is hidden](HiddenPhase.md), only 11 of the 111 minimum panels still identify every shift. They give no estimate of camera visibility or success on a new material.

Run `python -B contact/test_changing_loss.py`. The [plan](ChangingLossPlan.md) fixes the earlier examples and the new loss rule. The [search](changing_loss.py) uses per-visit masks. The [independent check](test_changing_loss.py) reconstructs the codes, finds pairs of distinguishing locations on each visit and checks every panel. It also projects every deletion pattern on each reported witness path.

A [longer walk](ContinuationLoss.md) can restore the distinction without adding sites.
