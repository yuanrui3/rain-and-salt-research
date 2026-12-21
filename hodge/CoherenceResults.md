# When averaging changes the winner

At the original corner, the [test of cross-site products](CoherencePlan.md) **passed**. The separate test of cross-block products **failed**. Both refer to the eight-second analytic stamp under the in-plane lights.

Each comparison subtracts Chart's mean squared error from Linear's. A negative difference favours Linear. We compare the error in how much the stamp changes the light at a fixed site. The centre uses one sample. The other three controls use the same 5 mm footprint. They include only individual squared errors, then also products within a texture block, then all products.

![The original corner and fifteen other placements across the four controls](coherence.svg)

## The original corner

| Component | Value × 1,000,000 |
|---|---:|
| Centre | -1.68528886 |
| Site weights D | -1.00896478 |
| Within-block products B | 1.06166542 |
| Across-block products C | -0.0403945126 |
| Same block D + B | 0.0527006326 |
| Full D + B + C | 0.01230612 |
| Site sign SD | 0.369908326 |
| Block sign SD | 0.166191471 |

The four decisions for Linear were **win**, **win**, **loss** and **loss** in figure order. D is the expected difference after giving each site's error vector an independent fair sign. D + B uses one sign per block. Both methods and all lamps at a given site get the same sign. The last two rows give standard deviations over these hypothetical signs. They do not measure uncertainty over surfaces.

## All placements

Each row covers sixteen placements of one surface. Win and loss refer to Linear at the centre and with all products. Among strict reversals, the two recovery counts ask how often a control restores the centre decision. A tie means at least one endpoint tied under the mean square rule. Unchanged counts only matching strict outcomes. The last column counts discrepancies with the original RMS rule over both endpoints, out of 32.

| Material | Lights | Win to loss | Loss to win | D recovers | D + B recovers | Tie | Unchanged | Rule differences |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| analytic | plane | 3 | 0 | 3 | 0 | 0 | 13 | 0 |
| analytic | outside | 0 | 0 | 0 | 0 | 0 | 16 | 0 |
| table | plane | 1 | 0 | 1 | 0 | 0 | 15 | 0 |
| table | outside | 0 | 0 | 0 | 0 | 0 | 16 | 0 |
| neural | plane | 0 | 0 | 0 | 0 | 0 | 16 | 0 |
| neural | outside | 0 | 0 | 0 | 0 | 0 | 16 | 0 |

The [archive](coherence.txt) gives material, x and y offset, lights, the eight unscaled values in table order, the four mean square decisions and the original centre and footprint RMS decisions. We checked all 384 original RMS errors, the independent texture reader and direct sums of sample products. The controls delete terms from a squared error calculation. They do not identify a causal step in the encoder or establish whether a viewer can see the differences.

Run `python -B hodge/coherence_score.py` and `python -B hodge/test_coherence_report.py`.
