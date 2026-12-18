# Case 03 · missing first · ±0 levels

96 training storms × 16 sites × two forecast orders. Errors are mean absolute errors. The order column compares signed differences between the two forecasts. The surface uses true coverage and predicted frost.

| Exposure estimate | Exposure | Thickness (mm) | Order (mm) | Roughness | Normal (°) |
|---|---:|---:|---:|---:|---:|
| known | 0.00000000 | 0.00000000 | 0.00000000 | 0.00021386 | 0.01380258 |
| fixed | 0.25000000 | 0.06849476 | 0.01329067 | 0.00229063 | 0.02687668 |
| last 17 | 0.08916219 | 0.02229219 | 0.00652459 | 0.00080941 | 0.01692206 |
| history 17 | 0.06238810 | 0.01633390 | 0.00593805 | 0.00070475 | 0.01638534 |
| last 128 | 0.07961019 | 0.01954122 | 0.00608590 | 0.00071848 | 0.01654754 |
| history 128 | 0.04975891 | 0.01273589 | 0.00534310 | 0.00057837 | 0.01582772 |
| last 4096 | 0.07929198 | 0.01944182 | 0.00606041 | 0.00070762 | 0.01650223 |
| history 4096 | 0.04918321 | 0.01256183 | 0.00530862 | 0.00055908 | 0.01574568 |

Dense history minus last thickness error is -0.00687999 mm. The 95% paired interval is [-0.00954547, -0.00449855] mm.

Reproduce with `python exposure/study.py --case 3`. [All conditions](REPORT.md)
