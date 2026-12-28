# Thirty lost occurrences came from two storm pairs

[Plan](DriftOrderLossPlan.md) · [Classification and individual rows](drift-order-loss.txt) · [Calculation](drift_order_loss.py) · [Independent check](test_drift_order_loss.py)

Three [signed integer formats](DriftOrderFixed.md) erased exactly the same 30 normal drift measurements. These were 16 bits per coordinate over ±1 and 12 or 16 bits per coordinate over ±1/8. The matches agree in assignment, training arm and pair index. The original assignment contributed none of these losses.

| Pair index, starting at zero | Lost occurrences | Open reference gates | Largest lost RMS |
| --- | ---: | ---: | ---: |
| 5 | 11 | 1 | 1.041381e-08 |
| 55 | 19 | 2 | 3.709548e-07 |

For all 30, the two schedules decoded to identical normals within each history at every registered site. The losses did not require cancellation between different history increments. Exact integer comparisons on the binary32 lattice ruled out a merely subthreshold residual. The two-half alternative with positive z reconstructed in binary32 also erased all 11 occurrences for pair 5, but preserved the 19 for pair 55. No tested encoder introduced nonzero drift at a previously zero pair.

## Classification

Count a loss when the per-pair RMS exceeds 10⁻¹² before encoding and falls to that threshold or below afterward. Count repeated assignments separately. Check for identical schedules within each history first, then identical histories within each schedule. Classify any remaining losses as exact contrast cancellation or a nonzero contrast below the threshold. Across all 33 assignments, 1468 of 1471 losses at 8 bits per coordinate over ±1 took the first form and three took the second. At 10 bits over ±1 the counts were 397 and one. All remaining formats produced only the first kind.

These are changes in a diagnostic of numerical update timing. They do not show that physical state vanished, that an image changed visibly or that the sample contains 30 independent storms.

[What did the lost measurements share?](DriftOrderGate.md)
