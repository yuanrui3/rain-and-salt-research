# Case 01 · calm · ±0 levels

96 training storms × 16 sites × two forecast orders. Errors are mean absolute errors. The order column compares signed differences between the two forecasts. The surface uses true coverage and predicted frost.

| Exposure estimate | Exposure | Thickness (mm) | Order (mm) | Roughness | Normal (°) |
|---|---:|---:|---:|---:|---:|
| known | 0.00000000 | 0.00000000 | 0.00000000 | 0.00021713 | 0.01398313 |
| fixed | 0.25000000 | 0.06124567 | 0.01193026 | 0.00185296 | 0.02422562 |
| last 17 | 0.25000000 | 0.06124567 | 0.01193026 | 0.00185296 | 0.02422562 |
| history 17 | 0.25000000 | 0.06124567 | 0.01193026 | 0.00185296 | 0.02422562 |
| last 128 | 0.25000000 | 0.06124567 | 0.01191865 | 0.00185143 | 0.02421168 |
| history 128 | 0.25000000 | 0.06124567 | 0.01191865 | 0.00185143 | 0.02421168 |
| last 4096 | 0.25000000 | 0.06124567 | 0.01192989 | 0.00185296 | 0.02422562 |
| history 4096 | 0.25000000 | 0.06124567 | 0.01192989 | 0.00185296 | 0.02422562 |

Dense history minus last thickness error is +0.00000000 mm. The 95% paired interval is [+0.00000000, +0.00000000] mm.

Reproduce with `python exposure/study.py --case 1`. [All conditions](REPORT.md)
