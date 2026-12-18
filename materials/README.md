# Can a learned surface correction stay attached?

This small CPU calibration fits a known synthetic ice signal in surface coordinates. It measures how well the network reproduces that function and whether the interface keeps detail in place. No game capture, photograph or real ice measurement enters the fit.

[Locked plan](Design.md) · [Results by surface and file hashes](results.txt) · [Model and reference](ice.py) · [Training](train.py) · [Checks](check.py)

## Results

Each of four held-out surface phases contributes 4096 locations observed at four withheld frost values. Scores average equally over surfaces. The final column measures absolute error in the signed roughness change between frost 0.15 and 0.95. Lower scores are better.

| Correction | Mean angular error | Roughness MAE | Change MAE |
|---|---:|---:|---:|
| Base | 1.78266° | 0.043132 | 0.069050 |
| Linear fit | 0.41602° | 0.014298 | 0.025828 |
| Quadratic fit | 0.41296° | 0.012584 | 0.023988 |
| Network with internal frost fixed | 0.28097° | 0.013662 | 0.040498 |
| Network with frost | 0.04929° | 0.000707 | 0.001198 |
| Exact analytic function | 0° | 0 | 0 |

The 915-parameter network captures the synthetic response more accurately than these linear and quadratic fits. Forcing the network's internal frost feature to 0.5 leaves the externally imposed frost envelope intact. That ablation produces a larger roughness-change error than either fitted polynomial. This is a test-time ablation of a trained model. A separately trained model without frost could do better.

The exact procedural reference remains available and is a stronger alternative here. We chose a nonlinear target using tanh, which is also the network's activation. All phases share a wave basis and test frost values interpolate between training values. The four held-out instances test new phase combinations only. These numbers cannot establish physical realism, transfer to new materials, a speedup or a reason to replace a good shader.

A [similarly sized table](../lookup/README.md) subsequently achieved lower error than the network on the paired weather experiment.

## What stays fixed

The caller supplies stable surface coordinates, a detail seed, scalar frost and an independent spatial support mask. The product of frost and mask multiplies the two local slope corrections, the roughness correction and the base frost roughness. This makes full thaw and removal from support exact by construction. The output has just a unit tangent-space normal and bounded roughness. It cannot edit contacts, geometry or simulation state.

No changes leaked outside the mask. Full thaw restored the unfrosted base and a local cut left retained values unchanged. Reprojecting common points through two planar perspective views and back gave a maximum channel difference below 5 × 10⁻¹⁵. Sampling the second view bilinearly on a 256 × 256 grid gave mean absolute channel error of 0.000267–0.000277 across surfaces. Replacing the surface ID in the second view raised that diagnostic to 0.01965–0.04144. This check can detect a severe registration fault. It bypasses engine motion vectors, occlusion, reflections, texture filtering and temporal antialiasing. Actual camera stability remains untested.

## Reproduce

Run from this folder with Python and NumPy. The recorded run used Python 3.12 and NumPy 2.3.5. The small model file includes fitted comparators. To check the provided model, run the second command alone.

```sh
python3 -B train.py
python3 -B check.py
```

```python
import numpy as np
from ice import load_model, evaluate

model = load_model()
uv = np.array([[0.1, 0.4], [0.3, 0.8]])
field = evaluate(uv, frost=0.7, instance=100, mask=[1, 0], model=model, mode="neural")
```

The ordered channels are nx, ny, nz and roughness. Use scalar or length-N frost and mask values in [0, 1]. Modes are `reference`, `base`, `linear`, `procedural` (quadratic), `frozen` and `neural`. For a history comparison, keep the same instance, coordinates and external support across alternative predictions for each trial. If the history supplies a pane-average frost intensity, treat its use at every UV as a synthetic scalar coupling exercise. It supplies no local frost boundary.
