# Case 11 · missing first · ±3 levels

96 training storms × 16 sites × two forecast orders. Errors are mean absolute errors. The order column compares signed differences between the two forecasts. The surface uses true coverage and predicted frost.

| Exposure estimate | Exposure | Thickness (mm) | Order (mm) | Roughness | Normal (°) |
|---|---:|---:|---:|---:|---:|
| known | 0.00000000 | 0.00000000 | 0.00000000 | 0.00021386 | 0.01380258 |
| fixed | 0.25000000 | 0.06849476 | 0.01329067 | 0.00229063 | 0.02687668 |
| last 17 | 0.21394857 | 0.05695151 | 0.01130671 | 0.00161061 | 0.02226824 |
| history 17 | 0.16272990 | 0.04347010 | 0.01069841 | 0.00131027 | 0.02030130 |
| last 128 | 0.20822652 | 0.05504170 | 0.01103760 | 0.00155826 | 0.02193617 |
| history 128 | 0.15845744 | 0.04199230 | 0.01041921 | 0.00125174 | 0.01993640 |
| last 4096 | 0.20839183 | 0.05512962 | 0.01105334 | 0.00154817 | 0.02183087 |
| history 4096 | 0.15904760 | 0.04203398 | 0.01041251 | 0.00125642 | 0.01998356 |

Dense history minus last thickness error is -0.01309564 mm. The 95% paired interval is [-0.01854204, -0.00830539] mm.

Reproduce with `python exposure/study.py --case 11`. [All conditions](REPORT.md)
