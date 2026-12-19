# Case 10 · quarter wind · ±3 levels

96 training storms × 16 sites × two forecast orders. Errors are mean absolute errors. The order column compares signed differences between the two forecasts. The surface uses true coverage and predicted frost.

| Exposure estimate | Exposure | Thickness (mm) | Order (mm) | Roughness | Normal (°) |
|---|---:|---:|---:|---:|---:|
| known | 0.00000000 | 0.00000000 | 0.00000000 | 0.00021646 | 0.01394776 |
| fixed | 0.25000000 | 0.06294730 | 0.01210087 | 0.00192469 | 0.02468404 |
| last 17 | 0.26745605 | 0.06582206 | 0.01238911 | 0.00190030 | 0.02456405 |
| history 17 | 0.23790487 | 0.05895626 | 0.01163813 | 0.00170114 | 0.02324640 |
| last 128 | 0.26349894 | 0.06484633 | 0.01231412 | 0.00188039 | 0.02445799 |
| history 128 | 0.23313904 | 0.05769124 | 0.01150019 | 0.00165999 | 0.02302333 |
| last 4096 | 0.26368093 | 0.06487330 | 0.01233220 | 0.00187902 | 0.02444931 |
| history 4096 | 0.23415597 | 0.05813592 | 0.01150521 | 0.00168031 | 0.02315522 |

Dense history minus last thickness error is -0.00673738 mm. The 95% paired interval is [-0.01146629, -0.00194728] mm.

Reproduce with `python exposure/study.py --case 10`. [All conditions](REPORT.md)
