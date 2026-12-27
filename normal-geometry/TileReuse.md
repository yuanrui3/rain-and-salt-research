# Exact reuse can conceal an earlier loss

The [45,100-byte record](MaterialRecord.md) contains 164 early and late tile pairs. Indexing repeated early tiles and recording changes to the late ones reduced the four synthetic fields to **18,846–24,356 bytes** each, including offsets. Reverse-order queries recovered every original tile. This establishes exact recovery of the packed bytes. Some different material predictions had already become identical by then. [Replaying inputs](ReplayCost.md) took 6,632 bytes for both arms including learned parameters and site features.

## Where the matches begin

The reference-derived coverage gate was closed in both weather orders for 63 of the 164 pairs. All 126 tiles from those pairs shared one code in each field. In the remaining 101 active pairs, at least one order had positive coverage. The continuous frost inputs differed between schedules on every active pair.

| Arm | Frost input | Active pairs matching before material packing | Active pairs matching after packing | Indexed active bytes | Indexed full bytes |
|---|---|---:|---:|---:|---:|
| both | byte | 53 | 53 | 20,022 | 20,227 |
| both | continuous | 0 | 10 | 24,066 | 24,271 |
| main | byte | 63 | 63 | 18,641 | 18,846 |
| main | continuous | 0 | 10 | 24,151 | 24,356 |

For byte inputs all active matches began when frost was rounded. With continuous inputs the ten matches per arm first appeared at the packing step. All ten in each arm differed by more than 10⁻¹² on at least one channel before packing. Among those matches the largest roughness difference was about 5.08 × 10⁻⁶ and the largest normal chord was about 1.40 × 10⁻⁶. The two material reconstructions agreed on every equality flag.

The product of frost and gate is a diagnostic, not the network input. The network sees frost separately. The gate scales its contribution. Exactly one weather order had zero coverage in 17 active pairs per field. A constructed nearly closed gate preserved a difference below tolerance that an exactly closed gate removed.

## Storage and access

The indexed layout stores unique early tiles in first-use order with an eight-bit count and fixed-width indices. Each late record starts with one bit for equality. Changed tiles use a 17-bit mask and store only changed header or site records. The 164 offsets cost 369 bytes. With no offsets the combined format used 18,477–23,987 bytes. A whole-tile dictionary was three bytes smaller than the combined format on the both arm with byte inputs. On the all-distinct control the whole-tile dictionary exceeded the original by 371 bytes.

The active subset alone used 27,775 bytes before reuse. Indexing still saved space in each field. Storing the inactive subset separately and adding a 21-byte routing map cost 104 more bytes per field than one indexed stream. These are format-specific counts on training predictions. They exclude executable code and assume a fixed site order and known dimensions.

* [Reuse plan](TileReusePlan.md), [bitstream](tile_reuse.py), [independent counts and queries](reuse_check.py), [all sizes](reuse-check.txt).
* [Gate split plan](ActiveReusePlan.md), [routing check](active_reuse.py), [conditional counts](active-reuse.txt).
* [Equality plan](ReuseOriginPlan.md), [two reconstruction paths](reuse_origin.py), [stage counts](reuse-origin.txt).
