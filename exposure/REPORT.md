# Exposure study results

[Design and limitations](README.md) · [Reproduction script](study.py)

Each row compares the dense history fit with the final reading alone. Negative differences favor history. The interval resamples storm templates. Conditions reuse weather, so rows cannot count as independent replications.

| Case | Pre-skip history | Noise (levels) | History minus last (mm) | 95% interval (mm) |
|---|---|---:|---:|---:|
| [00](case-00.md) | original | 0 | -0.00963818 | [-0.01300501, -0.00656941] |
| [01](case-01.md) | calm | 0 | +0.00000000 | [+0.00000000, +0.00000000] |
| [02](case-02.md) | quarter wind | 0 | -0.01776066 | [-0.02413246, -0.01216843] |
| [03](case-03.md) | missing first | 0 | -0.00687999 | [-0.00954547, -0.00449855] |
| [04](case-04.md) | original | 1 | -0.01969536 | [-0.02766667, -0.01287938] |
| [05](case-05.md) | calm | 1 | +0.00000000 | [+0.00000000, +0.00000000] |
