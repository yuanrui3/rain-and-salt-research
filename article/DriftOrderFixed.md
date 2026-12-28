# More bits reduce vector error but can change a ranking

[Plan](DriftOrderFixedPlan.md) · [Every assignment](drift-order-fixed.txt) · [Encoder](drift_order_fixed.py) · [Independent reconstruction](test_drift_order_fixed.py)

The [two-half test](DriftOrderXY.md) kept every inspected normal ranking when z stayed in binary32. Here we replace the two half values with signed integers. Across the same 32 training fold reassignments, going from 8 to 10 bits per coordinate over ±1 reduced the largest vector error from 0.005416 to 0.001365. The number of changed rankings **rose from 13 to 15**. Six previously matching reassignments changed direction even as their own maximum errors fell.

We stored x and y on a symmetric grid and reconstructed positive z in binary32. All inputs fit the tested ranges and all reconstructions were valid. We chose ±1/8 after inspecting this surface. Its results are retrospective. A different surface can exceed that support.

## Reassignments 1 through 32

Changes compare with the binary64 output on the same assignment. A joint decision requires lower thickness drift and higher drift in both byte-material channels for the stronger penalty. Lost counts are nonzero pair drifts that fell to at most 10⁻¹² RMS. Each arm has 32 × 164 pair occurrences, with the same storms appearing under different fits. No zero became nonzero.

| Range | Bits per normal | Maximum error | Normal changes | Joint changes | Lost main | Lost both |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ±1 | 16 | 5.416361e-03 | 13 | 9 | 706 | 719 |
| ±1 | 20 | 1.364625e-03 | 15 | 6 | 197 | 189 |
| ±1 | 24 | 3.423030e-04 | 7 | 4 | 14 | 20 |
| ±1 | 32 | 2.127165e-05 | 0 | 0 | 12 | 18 |
| ±1/8 | 16 | 6.887219e-04 | 11 | 5 | 32 | 41 |
| ±1/8 | 20 | 1.708906e-04 | 1 | 0 | 14 | 20 |
| ±1/8 | 24 | 4.273062e-05 | 0 | 0 | 12 | 18 |
| ±1/8 | 32 | 2.674016e-06 | 0 | 0 | 12 | 18 |

Even the settings preserving every pooled ranking lost some individual contrasts. The nominal bit counts exclude alignment, metadata, texture layout and decoding. They do not establish a reduction in game size.

## Original assignment

All eight settings kept the original higher normal drift and joint decision. At 8 bits per coordinate over ±1, 20 main and 26 higher-weight pairs lost drift. At 10 bits, each arm lost six. The narrower 8-bit grid lost one per arm. No other tested setting lost a nonzero pair on this assignment. A single preserved aggregate label conceals those losses.

[Which measurements vanished?](DriftOrderLoss.md)
