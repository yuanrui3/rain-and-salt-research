# What several sites reveal together

[Individually](Interior.md), each eight-bit neural site gave only two different answers for the current roughness difference. Taken together, seven sites distinguished all 33 possible past displacements immediately. No six sites sufficed. There were 15 minimum panels. The analytic control distinguished only 32 displacements at this precision, even with all 16 sites. This difference does not rank prediction accuracy.

The [follow-up](PanelPlan.md) assumes the same unknown displacement at every site and the known initial pair (128, 127). A selected site supplies its entire response function for the stated horizon. At horizon zero this is one signed difference. At larger horizons a single observation need not provide the function. The panel is fixed before the displacement is known.

## Smallest panel retaining the distinctions of all 16 sites

Both neural tables first reached 33 classes at zero ticks. Both analytic tables first reached 33 at one tick. Neither rounded base did so by 16 ticks. A panel matching the full base can consist of any one site because every base site has the same table. Site indices start at zero.

| Table | Bits | Future ticks | All-site classes | Minimum sites | Minimum panels | First panel in index order |
|---|---:|---:|---:|---:|---:|---|
| neural | 8 | 0 | 33 | 7 | 15 | 0, 4, 5, 7, 8, 13, 15 |
| neural | 8 | 1 | 33 | 4 | 16 | 0, 1, 5, 10 |
| neural | 8 | 4 | 33 | 2 | 5 | 1, 4 |
| neural | 8 | 5 | 33 | 2 | 15 | 0, 1 |
| neural | 8 | 16 | 33 | 1 | 5 | 0 |
| neural | 12 | 0 | 33 | 7 | 1 | 2, 5, 6, 7, 8, 10, 14 |
| neural | 12 | 1 | 33 | 3 | 2 | 2, 6, 15 |
| neural | 12 | 4 | 33 | 2 | 66 | 0, 1 |
| neural | 12 | 5 | 33 | 1 | 4 | 2 |
| neural | 12 | 16 | 33 | 1 | 15 | 0 |
| analytic | 8 | 0 | 32 | 6 | 1 | 5, 7, 9, 10, 11, 12 |
| analytic | 8 | 1 | 33 | 4 | 19 | 0, 1, 7, 11 |
| analytic | 8 | 4 | 33 | 2 | 10 | 0, 3 |
| analytic | 8 | 5 | 33 | 2 | 26 | 0, 3 |
| analytic | 8 | 16 | 33 | 1 | 6 | 0 |
| analytic | 12 | 0 | 32 | 10 | 11 | 1, 3, 4, 5, 6, 8, 9, 10, 11, 14 |
| analytic | 12 | 1 | 33 | 3 | 2 | 2, 3, 4 |
| analytic | 12 | 4 | 33 | 1 | 2 | 2 |
| analytic | 12 | 5 | 33 | 1 | 2 | 2 |
| analytic | 12 | 16 | 33 | 1 | 12 | 0 |
| base | 8 | 0 | 2 | 1 | 16 | 0 |
| base | 8 | 1 | 4 | 1 | 16 | 0 |
| base | 8 | 4 | 10 | 1 | 16 | 0 |
| base | 8 | 5 | 12 | 1 | 16 | 0 |
| base | 8 | 16 | 31 | 1 | 16 | 0 |
| base | 12 | 0 | 2 | 1 | 16 | 0 |
| base | 12 | 1 | 4 | 1 | 16 | 0 |
| base | 12 | 4 | 4 | 1 | 16 | 0 |
| base | 12 | 5 | 4 | 1 | 16 | 0 |
| base | 12 | 16 | 20 | 1 | 16 | 0 |

The [search](panel.py) marks every pair of displacements that a site distinguishes. It enumerates subsets by increasing size until their union matches the full set of distinctions. The [second search](test_panel.py) concatenates the selected sites’ integer labels and counts distinct tuples. Dropping sites can only merge classes, so retaining the full count also preserves the exact partition. Run `python -B contact/test_panel.py`.

These are enumerations of synthetic queries. The common displacement assumption can fail under local contact or different weather. No field measurements, independent test sites or sensor noise enter these results.

A [missing-site check](Fault.md) finds two displacements that only one of the 16 sites separates at the current time in eight-bit neural output.
