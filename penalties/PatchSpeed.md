# A two-level error under bounded cooling

The [speed-limited bound](PatchEnvelope.md) allows two levels of frost-code error for a five-bit conditioned index. That gap is attainable even with cooling limited to 1.5 mm ice equivalent per hour. It required a constructed grid start. **None of the 26 original starts exceeded one level** at the sampled times.

| Freezing speed (mm/h) | Air range across branches (°C) | Five-bit grid peak | Grid families above one | Six-bit grid peak |
|---:|---:|---:|---:|---:|
| 1 | −6.62 to −6.27 | 1 | 0 | 1 |
| 1.5 | −10.30 to −9.71 | 2 | 1 | 1 |
| 2 | −13.99 to −13.15 | 2 | 1 | 1 |

The maximum analytic bound at each speed matched each reported peak. Both widths gave a maximum bound and sampled peak of one for the original starts. We kept fetch and offshore position fixed per branch and solved for the air temperature giving the requested rate. The resulting forcing was common to the original and decoded states. These are controlled events, with no estimate of their frequency.

## One branch, two solver checks

Both two-level witnesses were on branch 22. At 1.5 mm/h and −10.15157 °C, grid index 28,742 decoded to 28,343. Their minute-50 codes were 104 and 102. The smaller distance to a half-integer rounding boundary was 0.005103 byte levels. The ten-second recurrence also gave a two-level gap at that time.

At 2 mm/h and −13.68013 °C, grid index 13,574 decoded to 13,972. At minute 35 the continuous solution gave 55 and 57, with a minimum rounding margin of 0.001094. **The ten-second recurrence gave a gap of one** at that same minute. The check covers these witness times only. The bound concerns the continuous model. A [shading check](PatchShade.md) follows the code errors through roughness and normals.

[Plan](PatchSpeedPlan.md) · [Computation](patch_speed.py) · [Scalar verification](test_patch_speed.py) · [Results](patch-speed.txt)

Each speed header includes the minimum and maximum imposed air temperatures. Rows give bits, original-start flag, maximum gap, families exceeding one, maximum bound, first maximizing branch, minute, input and decoded grid indices, two bytes and temperature. For a gap exceeding one the last two fields give the minimum rounding margin and the ten-second solver gap. Grid extrema use both ends of every occupied bin, since output is monotone within each bin.
