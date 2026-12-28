# What disappears at the surface?

At each of five observation times the coarse solver produced different thickness and unrounded frost inputs on six of 328 branches when the preview was saved early versus late. **All six had zero reference coverage.** The material returns a constant on those branches. Turning off frost rounding could not make this change visible under that mask.

The learned correction changed the unrounded frost input on all 185 open branches. For that case we compared three ways to calculate light from frost. The first keeps the original value. The second uses the nearest byte. The third shades twice, at the two neighboring byte values, and blends the resulting linear readings using the original fractional position. Every other input stays fixed.

| Learned commits, RMS | Raw frost | Nearest byte | Blend adjacent readings |
|---|---:|---:|---:|
| Simultaneous change | 0.000116002 | 0.000553416 | 0.000116010 |
| Mean of opposing sweeps versus own simultaneous change | 0.000000035 | 0.000677341 | 0.000000844 |
| Simultaneous change versus raw simultaneous change | 0 | 0.000541943 | 0.000000879 |
| Mean of opposing sweeps versus raw simultaneous change | 0.000000035 | 0.000388645 | 0.000000626 |

The [clock comparison](PreviewLight.md) uses signed weather-order responses and subtracts early from late. The raw simultaneous response is a computational reference for this table. It is not a measurement of physical truth. Blending reduced the discrepancy relative to nearest-byte shading, but its timing error still exceeded the raw timing error. The blend requires the original fraction and two shading evaluations. It cannot restore information lost from a byte-only save.

For a code k + u, shade k and k + 1 with weights 1 − u and u. Equivalently, choose the upper code if a uniform offset in [0,1] lies below u. For each pair we split the offset interval at the four fractions from two histories and two requests. Integrating the resulting signed change over the pieces recovered the blend. This verifies the mean before computing RMS. Averaging squared changes would answer another question.

The [report](preview-blend.txt) lists active branch counts at tolerance 10⁻¹², then RMS values and active pair counts at 10⁻¹⁰. The [code](pond_blend.py) checks both endpoint choices, reconstructs the original light scores and verifies the integral. The [plan](PreviewBlendPlan.md) followed inspection of the first clock results. No claim about performance, perceptual fidelity or generalization follows.

[Does the result survive a change of coverage mask?](GateReplay.md)
