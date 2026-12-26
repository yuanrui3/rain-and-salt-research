# Shading after identical liquid saves

The [protocol](RestartMaterialPlan.md) uses the [two warm orders](RestartResults.md) and a zero-heat reset. Times in seconds start at the save. Mild and strong name the first warm hour. The first three times measure positive support times frost. The remaining columns compare the two histories at 721 observations, with a distance threshold of 10⁻¹⁰.

| Solver | Frost | Mild | Strong | Reset | Normal first | Count | Roughness first | Count | Both first | Count |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Exact | Byte | 4730 | 4010 | 1140 | 4010 | 320 | 4010 | 320 | 4010 | 320 |
| Exact | Continuous | 4480 | 3770 | 900 | 3770 | 344 | 3770 | 344 | 3770 | 344 |
| 10 s | Byte | 4730 | 4020 | 1140 | 4020 | 319 | 4020 | 319 | 4020 | 319 |
| 10 s | Continuous | 4480 | 3770 | 900 | 3770 | 344 | 3770 | 344 | 3770 | 344 |

Both channels separated simultaneously with byte frost under both solvers.

Distances below are RMS over time and registered sites. Normal distances use chord length. The floor applies to the larger of the two errors of any common deterministic trajectory.

| Solver | Frost | Channel | Distance | Floor | Reset vs mild | Reset vs strong |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Exact | Byte | Normal | 0.000615857 | 0.000307928 | 0.006541456 | 0.006021065 |
| Exact | Byte | Roughness | 0.003442314 | 0.001721157 | 0.037585824 | 0.034645525 |
| Exact | Continuous | Normal | 0.000616029 | 0.000308015 | 0.006542614 | 0.006021870 |
| Exact | Continuous | Roughness | 0.003443272 | 0.001721636 | 0.037592752 | 0.034650390 |
| 10 s | Byte | Normal | 0.000615452 | 0.000307726 | 0.006542844 | 0.006022944 |
| 10 s | Byte | Roughness | 0.003440069 | 0.001720034 | 0.037594255 | 0.034656700 |
| 10 s | Continuous | Normal | 0.000615116 | 0.000307558 | 0.006544102 | 0.006024165 |
| 10 s | Continuous | Roughness | 0.003438170 | 0.001719085 | 0.037601842 | 0.034664021 |

This synthetic comparison does not measure visibility. Keeping heat can distinguish the two saves. Run `python normal-geometry/restart_material_score.py`.
