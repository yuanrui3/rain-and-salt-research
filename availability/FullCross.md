# A different assignment of the same four surfaces reversed a shading comparison

On the windshield, consider the forecast that knows the weather and which event came first, but has no frost reading. Under eight lights in the viewing plane, the lookup table had slightly smaller error than the network on the [original assignment](../sensitivity/Lighting.md). Giving **every night all four original surfaces** reversed that ranking at both replay resolutions. The reversal happened before we separated the surface patterns from their sampling locations. An [error decomposition](CrossOffset.md) traces both reversals to a change in how much material error canceled forecast error.

## What changed?

Each of 512 synthetic nights originally had one surface pattern and one set of 64 probe locations. We evaluated every night with each of the four original pattern and location pairs. Then we evaluated every pattern on every grid, including the twelve previously unpaired combinations. The forecasts, material models and lamps stayed fixed.

The score measures how much reversing two weather events changes the effect of idling with automatic defrost. We took the signed difference of the two action responses at each probe and lamp before computing absolute error against analytic shading at the replay state. The table gives neural error minus lookup error in millionths of signal. A negative entry favors the network.

| Replay step | Lights | State supplied | Assigned | Four original pairs | All 16 combinations |
|---|---|---|---:|---:|---:|
| 2 s | Plane | Replay | 222.71 | 223.10 | 258.82 |
| 2 s | Outside | Replay | 327.63 | 328.39 | 355.39 |
| 2 s | Plane | Weather and order | 4.40 | −1.65 | −12.90 |
| 2 s | Outside | Weather and order | −11.18 | −21.68 | −27.50 |
| 2 s | Plane | Also frost | 11.54 | 10.47 | 4.24 |
| 2 s | Outside | Also frost | −4.72 | −3.39 | −5.55 |
| 10 s | Plane | Replay | 224.86 | 224.76 | 261.06 |
| 10 s | Outside | Replay | 330.84 | 331.90 | 359.20 |
| 10 s | Plane | Weather and order | 4.66 | −1.14 | −12.22 |
| 10 s | Outside | Weather and order | −12.33 | −21.57 | −27.34 |
| 10 s | Plane | Also frost | 14.16 | 11.79 | 4.94 |
| 10 s | Outside | Also frost | −2.26 | −2.26 | −5.39 |

With replay states the table won on every individual pattern and grid combination after averaging over nights. With either forecast, every row contained combinations favoring each method. The full average therefore answers a question about a particular mixture of surfaces. It cannot select a winner for a specific windshield. The two replay resolutions reuse the same nights.

For example, in the two-second plane comparison with weather and order, redistributing the original pairs shifted the score by −6.05 millionths. Removing the pairing shifted it another −11.25. Varying only the pattern and only the grid from the original assignment gave shifts of −15.55 and −15.91. Adding those last two shifts would double count part of the change. The interaction was +14.15 millionths.

## Reproduction and limits

The [plan](FullCrossPlan.md) fixed a full enumeration before computing the new scores. Run `python -B availability/test_full_cross.py` for fabricated controls and `python -B availability/full_cross_score.py` for the [complete output](full_cross.txt). Columns A, D, P, G and F denote the assignment, diagonal, varying pattern alone, varying grid alone and full square. The lower, tie and higher counts compare F with A within nights. The last column gives the common strict sign across all 16 cell means or zero when there is none.

This checks sensitivity to assignment on previously examined training nights, four synthetic patterns and four grids. It does not measure generalization to new materials, visible differences or natural ice. The lights outside the plane also differ in elevation and number. No held-out group entered the comparison.
