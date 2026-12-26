# Correction to the independent normal check

The first attempt under the [published plan](SwitchPlan.md) stopped at the first RMS agreement check. This was the lower-weight neural material with reference coverage in all four cells. No substitution had yet been scored and no result table was produced.

The independent shader returns 164 pairs × 4 cells × 16 sites × 4 channels. Its first three channels are the normal components. The original expression `field[0, :, :3]` selected the first three sites and kept all four channels, including roughness. The [corrected reader](switch_check.py) uses `field[0, :, :, :3]` and requires the resulting shape to be 4 × 16 × 3.

Run `python coverage/test_switch_check.py`. A roughness change alone must give zero normal drift. Rotating one normal from (0,0,1) to (1,0,0) in one cell gives √2/4, whichever of the 16 sites and four cells is used. A change on a different pair must have no effect.

The corrected calculation starts from the beginning after publication of this check. The selected pair, materials, coverage choices, score, ±1e−9 tie band, 1e−12 agreement check and stopping rule are unchanged. The failed attempt supplies no evidence about the substitutions.
