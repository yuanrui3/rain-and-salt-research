# Case 02 · quarter wind · ±0 levels

96 training storms × 16 sites × two forecast orders. Errors are mean absolute errors. The order column compares signed differences between the two forecasts. The surface uses true coverage and predicted frost.

| Exposure estimate | Exposure | Thickness (mm) | Order (mm) | Roughness | Normal (°) |
|---|---:|---:|---:|---:|---:|
| known | 0.00000000 | 0.00000000 | 0.00000000 | 0.00021646 | 0.01394776 |
| fixed | 0.25000000 | 0.06294730 | 0.01210087 | 0.00192469 | 0.02468404 |
| last 17 | 0.14811198 | 0.03816031 | 0.00858110 | 0.00103202 | 0.01852591 |
| history 17 | 0.08654785 | 0.02151944 | 0.00718436 | 0.00076409 | 0.01667924 |
| last 128 | 0.14355469 | 0.03709428 | 0.00841976 | 0.00100601 | 0.01848997 |
| history 128 | 0.07802836 | 0.01938377 | 0.00691846 | 0.00071210 | 0.01657177 |
| last 4096 | 0.14348475 | 0.03707654 | 0.00842901 | 0.00100435 | 0.01848734 |
| history 4096 | 0.07774655 | 0.01931588 | 0.00691028 | 0.00071047 | 0.01658540 |

Dense history minus last thickness error is -0.01776066 mm. The 95% paired interval is [-0.02413246, -0.01216843] mm.

Reproduce with `python exposure/study.py --case 2`. [All conditions](REPORT.md)
