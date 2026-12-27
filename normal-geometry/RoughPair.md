# Roughness costs another 22 bits per ordered pair

On the same four synthetic training fields, storing the mean roughness and a signed difference took 22 bits per pair at the narrowest tested range. Two independently rounded endpoints needed 28 bits. Both passed the same peak endpoint and relative schedule drift criteria. The independent code retained much more endpoint precision.

| Difference range | Mean / difference bits | Passing allocations | Peak error | Relative drift error | Roughness bytes | With normals |
|---|---:|---:|---:|---:|---:|---:|
| Independent endpoints | 14 / 14 | 9 of 15 | .000031 | 7.48% | 18,368 | 49,036 |
| ±1 | 10 / 15 | 104 of 225 | .000503 | 5.42% | 16,400 | 47,068 |
| ±1/2 | 10 / 14 | 117 of 225 | .000503 | 5.48% | 15,744 | 46,412 |
| ±1/4 | 10 / 13 | 130 of 225 | .000503 | 5.55% | 15,088 | 45,756 |
| ±1/8 | 10 / 12 | 143 of 225 | .000501 | 5.53% | 14,432 | 45,100 |

Each row reports the unique least-bit passing allocation in that family and the worst errors across four fields. No training value overflowed. The first row uses the same width for both independent endpoints. All other rows quantize the arithmetic mean on [0,1] and the wet-first minus dry-first difference symmetrically with an exact zero. Adding and subtracting half the difference restores both estimates.

The change in the signed difference across schedules cancels mean rounding in real arithmetic. At ±1/8 with nine mean bits and twelve difference bits the peak error was .000991, above 1/1024. With ten mean bits and eleven difference bits the relative RMS drift error was 11.05%, above 10%. Independent 13-bit endpoints missed the drift target at 14.86%.

Each field contains 5,248 pairs, including both schedules. The [byte replay](rough_pack.py) reads a contiguous roughness stream from the second reconstruction. The last column adds 30,668 bytes for the [46-bit normal pairs](SlopeGuard.md) and 328 twelve-bit headers. That column is an arithmetic sum conditional on representable normals and fixed scales, without padding or metadata. A [complete byte replay](MaterialRecord.md) verified the smallest total. Both weather orders and reference-derived coverage were available. This does not measure a player save or a game's installed size.

See the [plan](RoughPairPlan.md), [sweep](rough_pair.py), [all scores and failures](rough-pair.txt) and [packed results](rough-pack.txt). Range zero in the tables of raw results denotes independent storage.
