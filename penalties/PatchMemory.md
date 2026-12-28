# Recognizing a branch does not guarantee a faithful restart

On the [13 cold continuations](PatchReturn.md), the initial frost byte distinguished every pair by construction. Even with exact heat retained, estimating the rime fraction from that byte reproduced **none of the 13 pairs exactly** through 184 minutes. All three initial roughness readings at all centres still matched the original on every branch. The first sampled separation changed in six pairs for each material.

## Two different tests

A lookup table given the pair identity needs just one distinguishing feature to select between its two known futures. If the feature ties, a common integer prediction at any site and minute must miss one branch by at least half their gap rounded up. Rounding the midpoint attains this bound. We maximize over the tied pairs and all recorded outputs.

The initial coverage byte left two pairs tied. An ice indicator left eight. For either feature, the largest future gap on tied pairs was 25 levels for the neural material and 26 for the analytic one, so the integer radius was 13 in both. Heat alone, rime alone and the frost byte each separated every pair. These are conditional lookup results with access to stored answers.

A restart instead runs the same physical model on reconstructed initial conditions. The main treatments retain exact heat. One clears rime, another sets each frozen branch to its pair's mean rime and a third divides the frost byte by the known depth-dependent packing multiplier, clips the result to [0,1] and uses zero for a vanishing multiplier. The mean uses both histories as a diagnostic. We retain all pairs even when initial readings change.

| Restart | Changed initial branches | Pairs ever separating | First-minute changes | Worst branch error | Mean pair maximum | Exact pairs | Worst contrast error, neural / analytic |
|---|---:|---:|---:|---:|---:|---:|---:|
| Full state | 0 | 13 | 0 | 0 | 0 | 13 | 0 / 0 |
| Clear rime | 0 | 12 | 13 | 37 | 15.69 | 0 | 26 / 26 |
| Pair mean on ice | 1 | 12 | 10 | 13 | 5.31 | 0 | 25 / 26 |
| Invert frost byte | 0 | 13 | 6 | 14 | 5.69 | 0 | 20 / 20 |

Errors are in roughness byte levels. First-minute changes include nonappearance. Each pair maximum spans both branches, 184 times and 16 sites. Contrast is wet-first minus dry-first. Copying the first branch onto the second prevented all separations. A failure of one inversion rule does not prove every decoder would fail. A [separate construction](PatchWitness.md) tests that stronger claim on a finite family.

[Plan](PatchMemoryPlan.md) · [Calculation](patch_memory.py) · [Independent check](test_patch_memory.py) · [Results](patch-memory.txt)

Lookup rows list ties, largest gap and integer radius. Restart rows follow the table order of statistics. The check reconstructs the initializations, solves minute by minute, verifies the initial probes and all subsequent bytes and checks each lookup radius by integer midpoints. These [selected training cases](PatchSource.md) do not establish a minimum save format.
