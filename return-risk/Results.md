# Average shading error under a peak constraint

The [protocol](Plan.md) averages squared error over initial heat, 721 observations and 16 sites. All gives the square root after equal weighting of the three forecast mean squares. Peak takes the maximum.

The display has 243,031 changed coordinates across the three forecasts. Each code stream covers all of them. Shared bytes include the original 8,868 bytes of interval boundaries. Each cell still stores two bytes.

| Layout | Weight bytes | Shared bytes | Within 245,780 bytes |
| --- | --- | --- | --- |
| Midpoint | 0 | 8,868 | yes |
| Bit 1 | 30,379 | 39,247 | yes |
| Bit 4 | 121,516 | 130,384 | yes |
| Bit 8 | 243,031 | 251,899 | no |
| One heat | — | 245,780 | yes |

Oracle and Free use transition locations directly. Oracle retains the peak constraint. Free drops it. Neither has a finite weight stream in this comparison. One heat uses a separate partition and is the single-state control.

## Normal chord

| Air (°C) | Prediction | Peak | RMS |
| --- | --- | --- | --- |
| -2 | Midpoint | 0.000250916562 | 0.000004231120 |
| -2 | Bit 1 | 0.000262216746 | 0.000004036975 |
| -2 | Bit 4 | 0.000262216746 | 0.000003590237 |
| -2 | Bit 8 | 0.000262216746 | 0.000003587678 |
| -2 | Oracle | 0.000262216746 | 0.000003587669 |
| -2 | Free | 0.000500542318 | 0.000003459317 |
| -2 | One heat | 0.000501833119 | 0.000001063556 |
| -3 | Midpoint | 0.000254959625 | 0.000007923466 |
| -3 | Bit 1 | 0.000262216746 | 0.000007386876 |
| -3 | Bit 4 | 0.000262216746 | 0.000006788205 |
| -3 | Bit 8 | 0.000262216746 | 0.000006784273 |
| -3 | Oracle | 0.000262216746 | 0.000006784260 |
| -3 | Free | 0.000507195465 | 0.000006355496 |
| -3 | One heat | 0.000509919247 | 0.000002042687 |
| -4 | Midpoint | 0.000262216746 | 0.000010372558 |
| -4 | Bit 1 | 0.000262216746 | 0.000009386947 |
| -4 | Bit 4 | 0.000262216746 | 0.000008819595 |
| -4 | Bit 8 | 0.000262216746 | 0.000008815434 |
| -4 | Oracle | 0.000262216746 | 0.000008815419 |
| -4 | Free | 0.000518706893 | 0.000007930518 |
| -4 | One heat | 0.000524433487 | 0.000002769739 |
| All | Midpoint | 0.000262216746 | 0.000007921987 |
| All | Bit 1 | 0.000262216746 | 0.000007279603 |
| All | Bit 4 | 0.000262216746 | 0.000006751661 |
| All | Bit 8 | 0.000262216746 | 0.000006748078 |
| All | Oracle | 0.000262216746 | 0.000006748065 |
| All | Free | 0.000518706893 | 0.000006198180 |
| All | One heat | 0.000524433487 | 0.000002079678 |

| Width | Qualifies against Midpoint | Also beats One heat |
| --- | --- | --- |
| 1 | yes | no |
| 4 | yes | no |
| 8 | no | no |

Smallest qualifying width against Midpoint is **1**. With the additional One heat comparison it is **none**.

## Roughness

| Air (°C) | Prediction | Peak | RMS |
| --- | --- | --- | --- |
| -2 | Midpoint | 0.001047460266 | 0.000023942726 |
| -2 | Bit 1 | 0.001075463782 | 0.000022694147 |
| -2 | Bit 4 | 0.001075463782 | 0.000020224812 |
| -2 | Bit 8 | 0.001075463782 | 0.000020210151 |
| -2 | Oracle | 0.001075463782 | 0.000020210100 |
| -2 | Free | 0.002075862168 | 0.000019572446 |
| -2 | One heat | 0.002094920533 | 0.000006012990 |
| -3 | Midpoint | 0.001074171247 | 0.000045801953 |
| -3 | Bit 1 | 0.001075463782 | 0.000042357069 |
| -3 | Bit 4 | 0.001075463782 | 0.000039542949 |
| -3 | Bit 8 | 0.001075463782 | 0.000039522479 |
| -3 | Oracle | 0.001075463782 | 0.000039522410 |
| -3 | Free | 0.002145093436 | 0.000036780747 |
| -3 | One heat | 0.002148342493 | 0.000011771164 |
| -4 | Midpoint | 0.001075463782 | 0.000060264826 |
| -4 | Bit 1 | 0.001075463782 | 0.000054289324 |
| -4 | Bit 4 | 0.001075463782 | 0.000051857619 |
| -4 | Bit 8 | 0.001075463782 | 0.000051837428 |
| -4 | Oracle | 0.001075463782 | 0.000051837356 |
| -4 | Free | 0.002147279952 | 0.000046134820 |
| -4 | One heat | 0.002150927563 | 0.000016099584 |
| All | Midpoint | 0.001075463782 | 0.000045836384 |
| All | Bit 1 | 0.001075463782 | 0.000041858796 |
| All | Bit 4 | 0.001075463782 | 0.000039420386 |
| All | Bit 8 | 0.001075463782 | 0.000039402181 |
| All | Oracle | 0.001075463782 | 0.000039402117 |
| All | Free | 0.002147279952 | 0.000035890229 |
| All | One heat | 0.002150927563 | 0.000012026539 |

| Width | Qualifies against Midpoint | Also beats One heat |
| --- | --- | --- |
| 1 | yes | no |
| 4 | yes | no |
| 8 | no | no |

Smallest qualifying width against Midpoint is **1**. With the additional One heat comparison it is **none**.

Total cut enclosure width is 4.763647e-24. The widest RMS interval due to this uncertainty spans 1.791665e-17. These diagnostics exclude floating-point roundoff.

Qualification requires the original display peak within 10⁻¹², the payload ceiling and an RMS decrease greater than 10⁻¹². Decisions use unrounded values. The uniform heat measure is hypothetical. The comparison does not predict perceived quality, random-access cost or the state for a later action.
