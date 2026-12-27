# Three different freeze flags and no shading change during thaw

We tried the [instantaneous records](PatchPair.md) as restart states on 26 previously selected synthetic training branches. During thaw, the eight-bit depth field changed whether ice was present at a sampled minute on three branches. **Every registered roughness and normal byte still agreed throughout thaw**, on both materials. Quantizing depth alone gave the same discrepancy count. Rime rounding alone gave none. A [timing check](PatchTiming.md) varies the observation offset within each minute.

| Weather | Depth / rime bits | Peak future coverage / frost gaps | Branches with a different ice flag | Peak roughness / normal component gaps on each material |
|---|---|---|---:|---|
| Thaw | 8 / 8 | 1 / 1 | 3 | 0 / 0 |
| Thaw | 9 / 7 | 1 / 0 | 0 | 0 / 0 |
| Cold | 8 / 8 | 1 / 1 | 0 | 1 / 1 |
| Cold | 9 / 7 | 1 / 1 | 0 | 1 / 1 |

The same entries held for continuous replay and the ten-second recurrence. Each row compares to the unquantized start under the same solver. The table gives maxima over minutes 1 through 184 and counts a branch once if it ever disagrees. No coverage or frost gap exceeded one level at the save or later in any treatment, so there was no first violation to report.

There were five liquid starts with full heat retained and **no frozen starts at or beyond 1.6 mm**. Clipping alone therefore changed nothing and this fixture cannot test loss of the deeper ice reserve. The selected histories and weather do not establish how often a freeze flag changes, or a uniform guarantee across future forcing. The [melt counterexample](PatchReset.md) remains possible.

The [independent replay](test_patch_replay.py) recomputes both paths with scalar heat equations, checks every coverage and frost byte, and reconstructs shading on distinct code pairs from scalar waves. The four phases and 16 centres are fixed. All inputs come from the synthetic training set.

[Plan](PatchReplayPlan.md) · [Computation](patch_replay.py) · [Results](patch-replay.txt)

The header gives starts, saturated starts and liquid starts. Rows give weather, recurrence seconds (0 for continuous), depth width and treatment. The next two groups of four give coverage and frost maxima, count over one on either input and count with a different freeze flag at save then in the future. Each final triple gives future roughness and normal-component maxima and branches over one on either, neural first and analytic second.
