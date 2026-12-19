# Exposure study results

[Design and limitations](README.md) · [Reproduction script](study.py)

On 96 synthetic training storms, earlier readings reduced mean absolute ice thickness error in all nine windy conditions. In the clean primary comparison, error fell from 0.01944 to 0.00980 mm (about 50%). In all three calm controls the two estimates tied exactly. These results concern a physics-based estimator with known weather. They leave performance on new storms and real observations open.

All twelve cases use the same NumPy reference. For cases 00–05, CUDA and NumPy selected identical candidates throughout. Cases 06–11 were computed and checked on CPU only.

Each row compares the dense history fit with the final reading alone. Negative differences favor history. The interval resamples storm templates. Conditions reuse weather, so rows cannot count as independent replications.

| Case | Pre-skip history | Noise (levels) | History minus last (mm) | 95% interval (mm) |
|---|---|---:|---:|---:|
| [00](case-00.md) | original | 0 | -0.00963818 | [-0.01300501, -0.00656941] |
| [01](case-01.md) | calm | 0 | +0.00000000 | [+0.00000000, +0.00000000] |
| [02](case-02.md) | quarter wind | 0 | -0.01776066 | [-0.02413246, -0.01216843] |
| [03](case-03.md) | missing first | 0 | -0.00687999 | [-0.00954547, -0.00449855] |
| [04](case-04.md) | original | 1 | -0.01969536 | [-0.02766667, -0.01287938] |
| [05](case-05.md) | calm | 1 | +0.00000000 | [+0.00000000, +0.00000000] |
| [06](case-06.md) | quarter wind | 1 | -0.01695288 | [-0.02402258, -0.01052346] |
| [07](case-07.md) | missing first | 1 | -0.01363991 | [-0.01975631, -0.00853352] |
| [08](case-08.md) | original | 3 | -0.02191979 | [-0.03079816, -0.01415702] |
| [09](case-09.md) | calm | 3 | +0.00000000 | [+0.00000000, +0.00000000] |
| [10](case-10.md) | quarter wind | 3 | -0.00673738 | [-0.01146629, -0.00194728] |
| [11](case-11.md) | missing first | 3 | -0.01309564 | [-0.01854204, -0.00830539] |
