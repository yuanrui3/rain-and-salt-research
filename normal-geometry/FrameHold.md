# Fewer frame changes can make a stored difference less stable

In an out-and-back rotation, keeping a tile header until the current normals no longer fit reduced header changes from 3,280 to 639–644. **The RMS jump of the ordered difference increased in all eight comparisons.** Changing how we store that difference reversed the result for the slope method. Its largest individual jumps still grew. [Five further motions](MotionTransfer.md) exposed angle failures. A [narrower slope interval](SlopeGuard.md) guarantees the target angle for pairs that fit.

## What moved

We rotated four synthetic training fields together about y, from 0° to 10° and back in 0.25° increments. At each of the 81 poses we encoded the two normals for each weather order comparison using the [tile formats](TileFrame.md). We undid the rotation after decoding. With exact arithmetic the original normals and their signed difference (the chord) should then be constant. We measured Euclidean changes between consecutive reconstructions, pooling squared lengths across all sites and transitions before taking the square root.

Refresh selects the nearest header at every pose. Retention starts the same way, then reuses each tile's previous header whenever the current unrounded coordinates fit. Neither policy sees the angle. Retention needs the previous 12 bits per tile, or 492 bytes per field if the last headers are otherwise unavailable.

| Center and chord coordinates | Policy | Header changes | Endpoint RMS × 10⁶ | Chord RMS × 10⁶ | Failed frames across four paths |
|---|---|---:|---:|---:|---:|
| Horizontal, horizontal | Refresh | 3,280 | 93.31–93.34 | 1.141–1.158 | 0 |
| Horizontal, horizontal | Retain | 639–640 | 97.16–97.18 | 1.308–1.319 | 3 |
| Slope, horizontal | Refresh | 3,280 | 93.13–93.24 | 1.139–1.156 | 0 |
| Slope, horizontal | Retain | 644 | 77.08–77.19 | 1.296–1.304 | 0 |
| Slope, transported | Refresh | 3,280 | 93.13–93.24 | .814–.854 | 0 |
| Slope, transported | Retain | 644 | 77.08–77.19 | .733–.741 | 0 |

Ranges span four fields. Counts of header changes are per field out of 26,240 tile transitions. Three retained horizontal-center frames exceeded 0.01° peak endpoint error, reaching 0.0100101°. All relative schedule drift errors stayed below 10%. No record overflowed. Refresh recovered the initial record on return. With retention, 45 horizontal-center or 47 slope headers differed from their starting values. Even with transport the final slope endpoint RMS discrepancy was about 46–48 × 10⁻⁶.

## Separate header changes from coordinate rounding

Keeping identical header decisions and rounding only the horizontal chord reproduced the direction of the increase in all eight comparisons. The share of squared chord jumps at header changes fell from about 24% to 6–7%. The groups contain different transitions under the two policies.

For slope centers we also matched the exact same transitions. On 17,713–17,715 transitions per field neither policy changed header, yet they used different frames. This group alone added 0.396–0.430 × 10⁻¹² to the total mean squared jump under retention. On transitions where both kept the same frame as each other, the contribution was exactly zero.

## Move the chord to a common tangent plane

For the slope method, let m be the unit local midpoint, z the vertical unit vector and d the signed chord. Store the first two components of

    d − (d·z)(m+z)/(1+m·z).

This shortest-arc parallel transport brings d to the tangent plane at z. Reverse the transport using the decoded midpoint. The two 13-bit components, two 10-bit center coordinates and header decisions stay fixed. An independent rotation formula checked the transport in both directions.

Transport lowered RMS chord jumps under both policies in every field, while increasing their peaks. For example, with retention on the main continuous field, the peak rose from 8.91 to 11.30 × 10⁻⁶. This is an equal-width calculation on one motion. It does not establish visible flicker, GPU cost or a general advantage on other motions.

## Reproduction

* [Retention plan](FrameHoldPlan.md), [policy](hold_policy.py), [path](frame_hold.py), [scalar checks](test_frame_hold.py) and [measurements](frame-hold.txt).
* [Rounding control plan](HoldAblationPlan.md), [implementation](hold_ablation.py) and [energy split](hold-ablation.txt).
* [Transport plan](TransportHoldPlan.md), [implementation](transport_hold.py) and [paired comparisons](transport-hold.txt).
