# Case 06 · quarter wind · ±1 levels

96 training storms × 16 sites × two forecast orders. Errors are mean absolute errors. The order column compares signed differences between the two forecasts. The surface uses true coverage and predicted frost.

| Exposure estimate | Exposure | Thickness (mm) | Order (mm) | Roughness | Normal (°) |
|---|---:|---:|---:|---:|---:|
| known | 0.00000000 | 0.00000000 | 0.00000000 | 0.00021646 | 0.01394776 |
| fixed | 0.25000000 | 0.06294730 | 0.01210087 | 0.00192469 | 0.02468404 |
| last 17 | 0.22310384 | 0.05747171 | 0.01155183 | 0.00153428 | 0.02196079 |
| history 17 | 0.16618856 | 0.04051540 | 0.01035371 | 0.00121727 | 0.01974377 |
| last 128 | 0.21808879 | 0.05624037 | 0.01138387 | 0.00150244 | 0.02181726 |
| history 128 | 0.16122945 | 0.03938981 | 0.01018271 | 0.00118869 | 0.01965717 |
| last 4096 | 0.21818733 | 0.05627054 | 0.01139258 | 0.00150852 | 0.02186717 |
| history 4096 | 0.16116444 | 0.03931766 | 0.01017546 | 0.00118600 | 0.01965501 |

Dense history minus last thickness error is -0.01695288 mm. The 95% paired interval is [-0.02402258, -0.01052346] mm.

Reproduce with `python exposure/study.py --case 6`. [All conditions](REPORT.md)
