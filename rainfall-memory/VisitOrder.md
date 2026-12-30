# Why a static fit cannot verify the order of surveys

A check on the unordered values can miss an error that changes a forecast. In this [constructed grid](test_visit_order.py), exchange two complete visits in one group. The [static report](report.py) stays byte-for-byte identical, including both joint optima. The errors of a [transferred change](Transfer.md) move in three textures.

Use three textures and three preparations. At visits 4 through 8 the base heights are 1, 2, 3, 2, 1 and the base area ratios are 1, 1, 2, 3, 3. Each cell contains the base pair and two further pairs obtained by adding .1 and .2 respectively to both coordinates. Swap visits 5 and 6 in one texture and preparation only. Every group still has the same multiset of visits. The static optimization can simply exchange the assignments for those visits.

The table gives sums of absolute area-ratio errors across 27 targets, before division by 27. Each target uses the two other textures as donors at the same preparation.

| Rule | Original | Swap |
|---|---:|---:|
| Donor mean | 0 | 2 |
| Keep visit 4 | 45 | 44 |
| Add donor change since visit 4 | 0 | 2 |
| Keep previous visit | 18 | 19 |
| Add donor change since previous visit | 0 | 6 |

From visit 5 to 6 the affected texture now falls by one while both others rise by one. The absolute error in the transferred increment is two for that texture. Each other texture has it as one of two donors, so each incurs error one. From visit 6 to 7 the affected texture rises by two while both others rise by one. The three absolute errors are one, one half and one half. Nothing changes at visit 8. This accounts for the sum of six in the last row.

Keep event keys bound to measurements when validating the input. The original archive reader also checks file size and checksum. This example changes invented records only and supplies no evidence of a mix-up in the archive.
