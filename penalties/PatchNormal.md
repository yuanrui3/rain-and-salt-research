# A restart can preserve every roughness byte and change a normal

On five of 26 finite families, the [exact roughness restart](PatchRestart.md) changed a quantized normal component at least once. Joint recovery needed more distinct messages on five families, yet every family's fixed-width bit requirement stayed unchanged. Extra distinctions fit within the unused binary codes.

| Exact output requested | Minimum messages | Median | Maximum | Largest bit width |
|---|---:|---:|---:|---:|
| Roughness | 1 | 1,015.5 | 6,355 | 13 |
| Three normal bytes | 1 | 613.5 | 3,890 | 12 |
| Both | 1 | 1,015.5 | 6,355 | 13 |

Counts refer to complete sequences covering both materials, all 16 centres and 184 sampled minutes. They charge only the conditional index. We grouped equal signatures even when separated in the candidate order. No sampled normal component reversed direction within a family. The calculation did not require that property. A [transfer experiment](PatchPhase.md) changes the material phase without reselecting the representatives.

## Deviations at the existing restart centres

| Roughness error cap | Material | Families with changed normal bytes | Largest component error | Largest angle |
|---|---|---:|---:|---:|
| 0 | Neural | 5 | 1 | 0.021133° |
| 0 | Analytic | 5 | 1 | 0.021596° |
| 1 | Neural | 21 | 1 | 0.062096° |
| 1 | Analytic | 21 | 1 | 0.061850° |

Angles use the underlying unit vectors. For both tolerances and both materials, each of the 21 nonsingleton families had an angular deviation above 10⁻⁸ degrees somewhere. These comparisons retain the original representative selection and do not optimize joint error. A numerical angle is not a visibility measurement.

[Plan](PatchNormalPlan.md) · [Calculation](patch_normal.py) · [Independent check](test_patch_normal.py) · [Results](patch-normal.txt)

We checked each attained code, including intermediate values. The independent computation reconstructed the event using scalar endpoint trajectories, rebuilt the material slopes, counted complete signatures by exact equality and compared angles via the cross product and dot product. The last column in the material rows counts families above the numerical angular threshold.
