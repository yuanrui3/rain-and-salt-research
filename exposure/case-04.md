# Case 04 · original · ±1 levels

96 training storms × 16 sites × two forecast orders. Errors are mean absolute errors. The order column compares signed differences between the two forecasts. The surface uses true coverage and predicted frost.

| Exposure estimate | Exposure | Thickness (mm) | Order (mm) | Roughness | Normal (°) |
|---|---:|---:|---:|---:|---:|
| known | 0.00000000 | 0.00000000 | 0.00000000 | 0.00021386 | 0.01380258 |
| fixed | 0.25000000 | 0.06849476 | 0.01329067 | 0.00229063 | 0.02687668 |
| last 17 | 0.15532430 | 0.04194764 | 0.00976721 | 0.00115331 | 0.01918361 |
| history 17 | 0.08746338 | 0.02284368 | 0.00851603 | 0.00083925 | 0.01720811 |
| last 128 | 0.14845785 | 0.03949623 | 0.00937838 | 0.00109827 | 0.01893958 |
| history 128 | 0.07709757 | 0.01976096 | 0.00788832 | 0.00073965 | 0.01672926 |
| last 4096 | 0.14851777 | 0.03949265 | 0.00936145 | 0.00108569 | 0.01883937 |
| history 4096 | 0.07726844 | 0.01979728 | 0.00787684 | 0.00075212 | 0.01684766 |

Dense history minus last thickness error is -0.01969536 mm. The 95% paired interval is [-0.02766667, -0.01287938] mm.

Reproduce with `python exposure/study.py --case 4`. [All conditions](REPORT.md)
