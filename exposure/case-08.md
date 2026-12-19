# Case 08 · original · ±3 levels

96 training storms × 16 sites × two forecast orders. Errors are mean absolute errors. The order column compares signed differences between the two forecasts. The surface uses true coverage and predicted frost.

| Exposure estimate | Exposure | Thickness (mm) | Order (mm) | Roughness | Normal (°) |
|---|---:|---:|---:|---:|---:|
| known | 0.00000000 | 0.00000000 | 0.00000000 | 0.00021386 | 0.01380258 |
| fixed | 0.25000000 | 0.06849476 | 0.01329067 | 0.00229063 | 0.02687668 |
| last 17 | 0.21394857 | 0.05695151 | 0.01130671 | 0.00161061 | 0.02226824 |
| history 17 | 0.13636271 | 0.03464104 | 0.01056146 | 0.00120869 | 0.01961848 |
| last 128 | 0.20822652 | 0.05504170 | 0.01103760 | 0.00155826 | 0.02193617 |
| history 128 | 0.13136800 | 0.03314101 | 0.01024244 | 0.00115031 | 0.01927253 |
| last 4096 | 0.20839183 | 0.05512962 | 0.01105334 | 0.00154817 | 0.02183087 |
| history 4096 | 0.13192034 | 0.03320984 | 0.01023641 | 0.00114859 | 0.01930372 |

Dense history minus last thickness error is -0.02191979 mm. The 95% paired interval is [-0.03079816, -0.01415702] mm.

Reproduce with `python exposure/study.py --case 8`. [All conditions](REPORT.md)
