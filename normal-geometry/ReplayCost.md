# Count the network before comparing storage

For these fixed 16 sites, **6,632 bytes** sufficed to replay both model arms from frost and reference coverage, including the learned arrays and site features. The smallest passing pair of separately indexed output streams took **48,618 bytes**. Replay requires running the network. The indexed layout directly retrieves already quantized outputs. The comparison measures payloads only. [Using independently predicted coverage](OwnCoverageCost.md) raised the minimum replay payload to 7,616 bytes.

## First check what repeated tiles hide

We examined the 101 active training pairs in each arm. Schedule drift is the early wet-first minus dry-first contrast minus the same contrast on the late schedule. Its energy is the sum of squared lengths over pairs and registered sites.

| Arm | Matching tiles under both inputs | Only under byte frost | Only under continuous frost | Neither |
|---|---:|---:|---:|---:|
| both | 10 | 43 | 0 | 48 |
| main | 10 | 53 | 0 | 38 |

The ten continuous matches per arm carried less than 0.000025% of the original continuous drift energy in either channel. The 53 and 63 byte matches carried 5.70–10.47%. Yet total squared drift after rounding frost to a byte and packing the material was 3.41–5.04 times the original across the two arms and channels. Large changes in other pairs outweighed the lost differences. A matching tile implies zero decoded drift. A single channel can also lose drift while the tile changes.

The [partition](ReuseDriftPlan.md) uses two [field reconstructions](reuse_fields.py) with [vector and scalar reductions](reuse_drift.py). See [all energy shares](reuse-drift.txt).

## Rounding earlier barely saved bytes at passing precision

We compared each reconstruction to continuous, unpacked model output. The gates require peak normal error ≤0.01°, peak roughness error ≤1/1024, and relative RMS drift error ≤10% separately for normals and roughness. With 12-bit frost, packed relative drift errors were 12.46–13.45% despite passing both endpoint limits. All depths from 13 through 16 passed, as did continuous input. The [indexed format](TileReuse.md) gave the following byte counts.

| Frost bits | both | main | Total |
|---|---:|---:|---:|
| 13 | 24,388 | 24,485 | 48,873 |
| 14 | 24,437 | 24,468 | 48,905 |
| 15 | 24,281 | 24,445 | 48,726 |
| 16 | 24,252 | 24,366 | 48,618 |
| Continuous | 24,271 | 24,356 | 48,627 |

The nine-byte advantage at 16 bits is specific to these repetitions. The field sizes are not monotone in frost depth. See the [plan](FrostBudgetPlan.md), [scorer](frost_budget.py) and [all depths](frost-budget.txt).

## Replaying the two arms

The [earlier input replay](StateReplayPlan.md) excluded the shared decoder parameters. Here the stream includes 915 weights and biases for the fixed 9–24–24–3 network plus 128 site feature values. Each of 164 records stores two original reference coverage bytes and eight frost values across arms and schedules. At 13 bits per frost value each record occupies 15 bytes. The joint payload with binary32 parameters is 4,172 + 2,460 bytes. A single arm uses 5,566 bytes. Using binary64 parameters raises the joint count to 10,804 bytes. Both precision choices passed at 13–16 bits and failed at 8–12. Arithmetic after loading uses binary64 in both cases.

The decoder assumes fixed topology, registered sites, known order and a prescribed layout. The reference coverage is privileged information and the two arms share it. Executable code, scene assets, provenance, runtime, alignment and the cost of predicting coverage are outside this comparison. Neither representation suffices to continue the physical simulation. See the [plan](ReplayCostPlan.md), [serialization](replay_cost.py), [scalar checks](test_replay_cost.py) and [all scores](replay-cost.txt).
