# The camera can suggest a change when the saved state is identical

A player checks a pond early or late during a skip. The simulation discards the preview and returns exactly the same state either way. Yet **75 of 164 synthetic weather pairs** showed a difference when we changed the order of the four lamp readings between visits. Measuring all four lamps at the same instant removed every difference in this read-only control.

The converse happened too. With the coarse solver, saving a preview changed the simulated thickness response by 0.000410 mm RMS between early and late checks. All four simultaneous light responses stayed unchanged. The [coverage check](PreviewBlend.md) locates the six changed branches outside the active surface mask.

## Separate the two clocks

We retained the [original 164 training pairs](README.md), including the 63 with both coverage gates closed. The intermediate state request came eight minutes after the common weather began or eight minutes before it ended. Saving that state changed how the solver split its work. The learned update changed 33 of 328 frost bytes at the end of the block. All 33 occurred among the 185 branches with an open reference gate.

For the light measurement alone we extended the final weather continuously from independent copies of each endpoint. The reference coverage gate stayed fixed. All lamps sampled at 120 seconds, or we sampled them in order at 15, 85, 155 and 225 seconds, or in reverse order. The view, four light directions, 16 sites and neural material stayed fixed. We subtracted dry-first from wet-first brightness for each request, then subtracted early from late. That leaves 10,496 signed values per comparison.

| Learned update with byte frost | RMS change | RMS difference from simultaneous change | Pairs with a change |
|---|---:|---:|---:|
| Read only, simultaneous | 0 | 0 | 0 |
| Read only, forward then reverse | 0.000736168 | 0.000736168 | 75 |
| Read only, mean of opposite sweeps | 0 | 0 | 0 |
| Saved, simultaneous | 0.000553416 | 0 | 26 |
| Saved, both forward | 0.000587069 | 0.000790002 | 53 |
| Saved, forward then reverse | 0.000675257 | 0.000857837 | 76 |
| Saved, mean of opposite sweeps | 0.000423943 | 0.000677341 | 53 |

The mean uses signed values before squaring. A pair counts if any site and lamp changes by more than 10⁻¹⁰. All quantities use linear simulated light. These tests do not establish what a player would notice.

## Why reversal only partly helps

Write E and L for the weather-order response after early and late requests. F and R denote sampling order. Averaging L(R) − E(F) and L(F) − E(R) gives exactly the mean of L(F) − E(F) and L(R) − E(R). When the preview is discarded, each same-clock difference vanishes. With saved states this identity gives a mean across two observation times for each lamp. It need not give the value at their midpoint.

The [report](preview-light.txt) includes both crossed directions, both same-clock sweeps, continuous and coarse controls, and frost before and after rounding. FR means early forward and late reverse. The [calculation](preview_light.py) checks earlier physical results and verifies the clock identity. A [second implementation](preview_check.py) reconstructs all 72 rows by scalar continuation and lamp-first subtraction, sharing the original physics coefficients, training fit and neural material. The check also uses an invented nonlinear update to distinguish branch and paired drift. See the [design](PreviewLightPlan.md) and [verification plan](PreviewCheckPlan.md).

[Does averaging still help when sweep duration depends on the weather?](PondDelay.md)
