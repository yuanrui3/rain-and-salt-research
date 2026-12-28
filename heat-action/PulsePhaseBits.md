# Six bits preserve the pass decision. Eight can preserve the exact mean.

In the [replay example](PulseUnknown.md), knowing which of **64 equal intervals** contains the clock offset gives the same pass or fail decision as knowing the exact offset, at every tested spacing and throughout the proven tail. The mean errors can still differ. To match the exact mean at every spacing with a single equal partition, use **176 labels**. A fixed-width field takes eight bits.

The distinction matters even at eight bits. Dividing the offset into 256 equal intervals does *not* reproduce the exact mean at every spacing. At B = 953 the necessary partition count is a multiple of 176. Matching decision boundaries is more important here than using every available label.

## What the decoder receives

The save identifies one of K = 88 equal cells for threshold q. The pulse resets rime when t ≤ q. The decoder receives the clock label floor(Bt − φ) and the offset label floor(Hφ). The three variables q, t and φ are independent and uniform on [0,1). We keep B ≥ 176. A pass means at most one wrong timestamp on average among 541, of which 351 distinguish the two outcomes.

| Offset labels H | Extra bits | First pass | Permanent pass from | Lost passes |
|---:|---:|---:|---:|---:|
| 1 | 0 | 968 | 1,761 | 392 |
| 2 | 1 | 968 | 1,189 | 112 |
| 4 | 2 | 968 | 1,035 | 30 |
| 8 | 3 | 960 | 960 | 8 |
| 16 | 4 | 954 | 954 | 2 |
| 32 | 5 | 953 | 953 | 1 |
| 64 | 6 | 952 | 952 | 0 |
| 128 | 7 | 952 | 952 | 0 |
| 176 | 8 | 952 | 952 | 0 |
| 256 | 8 | 952 | 952 | 0 |

Lost passes count integer spacing denominators that pass with exact offset but fail with that label. Every partition can ignore its offset label. The earlier [no-offset bound](PulseUnknown.md) therefore covers all B ≥ 1,904. Extra bits count only an offset label, excluding the save and clock label. The experiment compares the listed partitions without optimizing over arbitrary encodings.

## Where information is lost

Fix a save-cell midpoint m. Given the time bin and offset label, the conditional density of t has a trapezoid shape. For an interior bin it is symmetric about the bin center computed at the middle of the offset interval. The conditional q is symmetric about m. Comparing those two centers gives the majority reset decision. The clipped endpoint bins lie entirely on the correct side of m since B ≥ 2K.

Equivalently the decoder places a switch at the clock boundary nearest m for the middle offset of the reported interval. The actual switch can be at most one spacing from m, hence stays inside the save cell. In clock units, squared displacement from m controls the integrated error as in the [known-phase calculation](PulseOffset.md).

For exact offset, the nearest boundary changes at

    c = fractional_part(Bm − 1/2).

Only the offset interval containing c can add error. Let δ be the distance from c to the nearer end of that interval, zero for a grid boundary. The decoder uses the wrong neighboring switch for a segment of length δ. At distance u from the switch change, the extra squared displacement is (1/2 + u)² − (1/2 − u)² = 2u. Integrating this from 0 to δ gives δ².

The total expected mistake count is therefore

    351/(4K) + 351K/(12B²) + 351/B² times the sum of δ² over save cells.

## Exact equality

Every extra term vanishes exactly when all c land on offset boundaries. For the first cell this requires H(B − K)/(2K) to be an integer. This condition also works for every other cell because consecutive switch positions differ by B/K before wrapping, and HB/K is then integral. Thus the smallest number of equal labels for one spacing is

    2K / gcd(B − K, 2K).

At B = 952 this gives 11. At B = 953 it gives 176, proving that the universal count cannot be smaller. At B = 968 one label suffices.

The [check](pulse_phase_bits.py) independently integrates the two possible outcomes for each combination of reported labels and save cell on small grids, including partial bins. The [exact results](pulse-phase-bits.txt) and [plan](PulsePhaseBitsPlan.md) concern a synthetic two-millisecond interval. No game replay or storage budget was measured.
