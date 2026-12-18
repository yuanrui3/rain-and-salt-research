# Case 00 · original · ±0 levels

96 training storms × 16 sites × two forecast orders. Errors are mean absolute errors. The order column compares signed differences between the two forecasts. The surface uses true coverage and predicted frost.

| Exposure estimate | Exposure | Thickness (mm) | Order (mm) | Roughness | Normal (°) |
|---|---:|---:|---:|---:|---:|
| known | 0.00000000 | 0.00000000 | 0.00000000 | 0.00021386 | 0.01380258 |
| fixed | 0.25000000 | 0.06849476 | 0.01329067 | 0.00229063 | 0.02687668 |
| last 17 | 0.08916219 | 0.02229219 | 0.00652459 | 0.00080941 | 0.01692206 |
| history 17 | 0.05550130 | 0.01429569 | 0.00593291 | 0.00068777 | 0.01631286 |
| last 128 | 0.07961019 | 0.01954122 | 0.00608590 | 0.00071848 | 0.01654754 |
| history 128 | 0.04081217 | 0.00998319 | 0.00531643 | 0.00055613 | 0.01571983 |
| last 4096 | 0.07929198 | 0.01944182 | 0.00606041 | 0.00070762 | 0.01650223 |
| history 4096 | 0.04019117 | 0.00980364 | 0.00528128 | 0.00053535 | 0.01563259 |

Dense history minus last thickness error is -0.00963818 mm. The 95% paired interval is [-0.01300501, -0.00656941] mm.

The clean primary comparison meets the [development criteria](README.md).

Reproduce with `python exposure/study.py --case 0`. [All conditions](REPORT.md)
