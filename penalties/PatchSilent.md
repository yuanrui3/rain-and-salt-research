# The ice flag can disagree while both shading inputs are zero

At every simultaneous observation where the original and decoded paths disagreed on whether ice remained, **both produced zero coverage and zero frost**. The two paths therefore gave the same registered roughness and normal bytes. This holds even between sampled seconds under the continuous thaw law. It does not establish shading agreement at other times. An [integer-second scan](PatchBetween.md) finds a two-level roughness difference outside those instants.

| Solver | Depth/event pairs with any disagreement | Pairs caught at integer seconds | Disagreeing pair-seconds | Largest relevant depth gap |
|---|---:|---:|---:|---:|
| Continuous | 144,636 | 144,636 | 318,958 | 4 µm |
| Ten-second, held | 26,964 | 26,964 | 269,640 | 4 µm |

The cold control had none. We used the [minute dictionary](PatchCodec.md) unchanged and the same 26 rows per continuation as the [offset test](PatchOffset.md). Pair-seconds count disagreeing integer timestamps, including the event endpoint. They are not integrals of continuous time.

## Why the bytes agree

During thaw both columns lose the same depth until the first melt. At that instant the deeper column retains at most the initial depth difference. Its remaining ice can only decrease. The ten-second solver can overshoot the first crossing, which also leaves at most that difference. Between ticks we hold its last completed state.

The largest depth displacement anywhere in the dictionary is 96 µm. Restricting to pairs with a flag mismatch reduces the maximum to 4 µm. At that thickness the raw coverage signal is at most 0.007817 levels. Even allowing full rime, frost is at most 0.004058 levels. Both are below the half-level threshold. Liquid already has zero inputs. At that code pair, both materials give normal bytes (128,128,255) and roughness 23 at all tested sites and phases.

The [independent audit](test_patch_silent.py) compares integer counts with the earlier archive, evaluates scalar heat and rime at the first sampled disagreement for each affected pair and checks the solver on a maximum-gap witness. A rendered patch cannot resolve this flag distinction at the instant it occurs. This result concerns a synthetic readout and does not establish visual equivalence of a whole scene.

[Plan](PatchSilentPlan.md) · [Computation](patch_silent.py) · [Results](patch-silent.txt)

Rows give weather, solver step, maximum depth displacement, affected pairs at any instant and at integer seconds, disagreeing pair-seconds, maximum displacement among affected pairs, witness indices and upper bounds for the two raw signals. Depth differences are in micrometres.
