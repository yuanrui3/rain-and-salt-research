# Two calibration readings can suffice when reading errors drift slowly

In a synthetic surface test we know the material and phase but only the neighborhood of a site. We can read the same site at chosen calibration levels and then observe its unknown current level. Each integer roughness reading has an error of at most one code, changing by at most one code at each step. We want the current level to be unique even if the site is ambiguous.

**Read level 15, then 5, then the target.** This sequence resolved every tested different-level conflict in both phase banks. Reversing the calibrations on the second bank left 329 conflicts. Under independent errors the two directions had identical performance and both left 1,520 conflicts there.

## Selection

We compared all ordered sequences of distinct calibration levels at increasing lengths. At phases 100–260, the neural and analytic materials together gave 2,498,303 combinations of neighboring sites and different target levels within two codes at the target. All known sites separated their own levels. The best single calibration, level 12, left 3,484 conflicts. Of 272 ordered pairs, 13 resolved every conflict. We took the first in lexicographic order. Under independent errors it left 1,795 conflicts. The earlier order (5,13) left 2,382 with independent errors and 238 with bounded changes.

The [gap criterion](GapPath.md) tests whether the difference in the two predicted readings changes by more than two codes on either transition. Reversal preserves the magnitude of the first change but can alter the final change into the target. We checked every remaining point-compatible case by propagating error pairs. See the [selection plan](AnchorShortPlan.md), [search](anchor_short.py) and [phase counts](anchor-short.txt).

## Fixed comparison on phases 261–388

| Order | Neural conflicts | Neural phases affected | Analytic conflicts | Analytic phases affected |
|---|---:|---:|---:|---:|
| 15, 5 | 0 | 0 | 0 | 0 |
| 5, 15 | 194 | 47 | 135 | 36 |
| 5, 13 | 97 | 52 | 82 | 43 |
| 13, 5 | 195 | 90 | 198 | 95 |

The two directions using 5 and 13 shared 55 neural and 45 analytic conflicts. We fixed the four orders before this comparison. Direct enumeration of possible readings agreed with the criterion. This bank was already inspected in the [longer sequence experiment](AnchorOrder.md). There is no independent holdout or measured calibration timing here. The step limit applies per reading regardless of the physical separation between levels. A [distance-based allowance](AnchorTravel.md) restores hundreds of conflicts. See the [comparison plan](AnchorShortTransferPlan.md), [verification](anchor_short_transfer.py) and [totals](anchor-short-transfer.txt).
