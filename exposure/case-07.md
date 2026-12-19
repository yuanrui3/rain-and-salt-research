# Case 07 · missing first · ±1 levels

96 training storms × 16 sites × two forecast orders. Errors are mean absolute errors. The order column compares signed differences between the two forecasts. The surface uses true coverage and predicted frost.

| Exposure estimate | Exposure | Thickness (mm) | Order (mm) | Roughness | Normal (°) |
|---|---:|---:|---:|---:|---:|
| known | 0.00000000 | 0.00000000 | 0.00000000 | 0.00021386 | 0.01380258 |
| fixed | 0.25000000 | 0.06849476 | 0.01329067 | 0.00229063 | 0.02687668 |
| last 17 | 0.15532430 | 0.04194764 | 0.00976721 | 0.00115331 | 0.01918361 |
| history 17 | 0.10779826 | 0.02860276 | 0.00861371 | 0.00089170 | 0.01752530 |
| last 128 | 0.14845785 | 0.03949623 | 0.00937838 | 0.00109827 | 0.01893958 |
| history 128 | 0.09807332 | 0.02584994 | 0.00800193 | 0.00080017 | 0.01708307 |
| last 4096 | 0.14851777 | 0.03949265 | 0.00936145 | 0.00108569 | 0.01883937 |
| history 4096 | 0.09834719 | 0.02585274 | 0.00799314 | 0.00079986 | 0.01711025 |

Dense history minus last thickness error is -0.01363991 mm. The 95% paired interval is [-0.01975631, -0.00853352] mm.

Reproduce with `python exposure/study.py --case 7`. [All conditions](REPORT.md)
