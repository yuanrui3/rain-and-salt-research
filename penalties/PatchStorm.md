# Coverage hides code differences in synthetic storm pairs

Across the [164 selected training pairs](PatchSource.md), 98 pairs ended the common block with different packed frost codes. In **13 of those 98 pairs**, the two branches returned identical roughness bytes at all 16 sites, even when queried at the current code and its two clipped neighbours. The count held separately for the learned and analytic materials. A [membership and rounding check](PatchCollision.md) traced the same pairs in both materials. Setting coverage to one throughout removed all such collisions in both. This is a controlled change to the observation, with the simulated endpoints fixed.

## Two different questions

For a single endpoint we supply its coverage and ask whether any other code in 0 through 217 could give the same readings at that coverage. Each code gets the same three probes. We allow no error, one bounded offset shared across the patch or one offset per centre fixed across the three probes. The three cases follow the [calibration experiment](PatchBias.md). Each competing explanation may have its own offsets.

For the pair comparison we use the two actual codes at their respective coverage values and withhold coverage itself from the observer. This asks whether the readings alone can distinguish these particular histories. The pair count can be small even when many endpoints have other plausible alternatives.

| Full patch with original coverage | Zero gate (143) | Partial gate (74) | Full gate (111) | Pairs with neither / one / both endpoints ambiguous | Different-code pairs compatible |
|---|---:|---:|---:|---:|---:|
| No error | 143 | 27 | 0 | 72 / 14 / 78 | 13 |
| Shared offset | 143 | 30 | 0 | 72 / 11 / 81 | 13 |
| Per-centre offsets | 143 | 30 | 0 | 72 / 11 / 81 | 13 |

Entries in the first three columns count ambiguous endpoints. Both materials gave the same aggregate entries. At zero coverage, all 218 alternatives including the true code give the same response. Even among partially covered endpoints, the largest gap to an admissible alternative reached 217. Under the unit-gate control, every full-patch query identified its endpoint uniquely in all three error models.

The sparse designs selected on phase zero need separate assessment because this storm test uses phase 100. For example, at unit coverage the shared-offset design using centres 2 and 14 admitted alternatives on 309 learned and 295 analytic endpoints. Only the comparison with coverage changed at the same phase isolates the effect of coverage.

## Interpretation and checks

An observer who knows the simulation can reject physically unlikely codes. Our single-endpoint diagnostic deliberately uses the entire alphabet. The alternative probes change the packed code, leaving the gate fixed. They do not simulate three weather episodes. The tests measure rounded roughness, without normal information, a camera or a visibility criterion. The histories are paired synthetic examples previously used in model development.

[Plan](PatchStormPlan.md) · [Computation](patch_storm.py) · [Independent replay](test_patch_storm.py) · [All results](patch-storm.txt)

The check replays the first four events, verifies the polynomial packing, rebuilds every roughness byte with scalar material calculations and enumerates offset pairs. After model, gate, error model and design, each row gives ambiguous endpoint count and maximum distance for zero, partial and full original coverage. It then gives counts of pairs with zero, one or two ambiguous endpoints and the different-code pair collision count.
