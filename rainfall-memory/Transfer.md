# One earlier survey helps on average, with gains concentrated in one soil texture

In a [laboratory rainfall series](https://doi.org/10.1029/2022EA002642), how well can we predict surface relief after skipping two to four events? For a soil group measured at visit 4, add the average change observed in the other two textures with the same preparation. The [design](https://github.com/yuanrui3/rain-and-salt-research/blob/f507392769aaffbfb09f6622bcd0bc13ad50933a/rainfall-memory/Forecast.md) fixed this comparison after we had seen the earlier [fit bounds](Results.md) and before computing transfer errors.

**Height error fell from 0.77222 to 0.57605 mm on average compared with predicting the other textures' mean directly.** Simply carrying forward visit 4 gave 1.28321 mm. The pooled criterion passed. The consistency criterion failed. The change rule improved on the library in L alone. Its gains there outweighed losses in LS and SL. A more recent survey gave a lower mean error, even when carried forward unchanged.

## Mean absolute errors

H measures the standard deviation of surface heights in mm. T measures surface area divided by projected area. Each target is the mean over three distinct reported pairs. Interpreting this as a tray average requires complete coverage. We never link individual trays. The 27 targets per channel comprise three textures, three preparations and visits 6–8. Each excluded texture contributes nine. The library includes the two other textures at the target visit. Keep copies the retained survey. Apply adds the library change since that survey. Recent uses the visit immediately before each target.

| Measure | Excluded texture | Library | Keep 4 | Apply 4 | Keep recent | Apply recent |
|---|---|---:|---:|---:|---:|---:|
| H | all | 0.77222 | 1.28321 | 0.57605 | 0.43309 | 0.18753 |
| H | L | 1.07704 | 1.12741 | 0.43259 | 0.42556 | 0.24093 |
| H | LS | 0.83944 | 1.76037 | 0.85463 | 0.47926 | 0.23630 |
| H | SL | 0.40019 | 0.96185 | 0.44093 | 0.39444 | 0.08537 |
| T | all | 0.14556 | 0.25074 | 0.04444 | 0.06086 | 0.02938 |
| T | L | 0.19481 | 0.23963 | 0.02667 | 0.06222 | 0.02685 |
| T | LS | 0.19352 | 0.22815 | 0.05352 | 0.04111 | 0.03000 |
| T | SL | 0.04833 | 0.28444 | 0.05315 | 0.07926 | 0.03130 |

The [exact results](forecast.txt) give every split and comparison before rounding. For H, Apply 4 beat both controls in preparation R2 and at gaps of two and three events. It lost to both in R1 and to the library in R3 and at four events. For the descriptive T comparison it beat both overall, in L and LS, in R2 and R3 and at every gap. It lost to the library in SL and to both controls in R1. No grouped comparison of Apply 4 with either control tied.

| Effect of refreshing Apply | Better | Tie | Worse |
|---|---:|---:|---:|
| H refresh | 19 | 0 | 8 |
| T refresh | 20 | 0 | 7 |

| Predictions below the physical minimum | Library | Keep 4 | Apply 4 | Keep recent | Apply recent |
|---|---:|---:|---:|---:|---:|
| H below range | 0 | 0 | 0 | 0 | 0 |
| T below range | 0 | 0 | 1 | 0 | 0 |

One predicted area ratio fell below one. It remains in the errors. The additive rule gives exactly the same value after a direct jump or a succession of smaller steps. This consistency alone guarantees neither physical validity nor accuracy.

Refreshing requires more visits across the series. This retrospective comparison uses complete donor trajectories on one known schedule. Stable differences among groups could explain the improvement. The experiment cannot isolate chronological order, establish performance under unfamiliar storms or validate a learned model. The observations share groups and visits.

## Reproduction

With the [two original CSV files](README.md#input-requirements) from [Herodowicz-Mleczak et al. (2022)](https://doi.org/10.5281/zenodo.7074990), run `python -B rainfall-memory/forecast.py DIRECTORY` and compare stdout with [forecast.txt](forecast.txt). The scorer first requires the earlier aggregate to reproduce. It checks each signed error directly from sums of triples, independently of the transfer routine. The ordinary offline run checks invented examples, corrupted reports, exact partitions and the tables here. Regenerating the measured errors requires the original files.
