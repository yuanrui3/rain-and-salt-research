# Correcting every confirmed release still leaves a longer-night deficit

[Design](CoupledAuditClearPlan.md) · [Scores](coupled-audit-clear.txt) · [Calculation](coupled_audit_clear.py) · [Independent check](test_coupled_audit_clear.py)

The original [release diagnostic](melt.txt) identified 84 longer histories where both numerical references were clear after idling. Even giving the streaming predictor the correct zero on all 84 left it less accurate than coarse physics on the mean effect of idling. The neural roughness gap fell from +0.007204 to +0.004706. **On 47 of the 84 affected nights, correcting the idle endpoint actually increased the action error.**

| Nights | Scored response | Original | Correct residuals above 0.20 on clear branches | Correct every confirmed clear branch |
|---|---|---:|---:|---:|
| Ordinary | Intensity | −0.020045 | −0.027862 | −0.032457 |
| Ordinary | Analytic roughness | −0.008274 | −0.011343 | −0.012808 |
| Ordinary | Neural roughness | −0.008450 | −0.011525 | −0.012978 |
| Longer | Intensity | +0.013048 | +0.008459 | +0.006127 |
| Longer | Analytic roughness | +0.007294 | +0.005432 | +0.004788 |
| Longer | Neural roughness | +0.007204 | +0.005348 | +0.004706 |

Entries are streaming minus coarse mean absolute error in the signed idle minus parked contrast. Each split retains all 128 nights with both weather orders. Coarse predictions were already zero on the confirmed branches, so applying the correction to both methods produced the same results.

## Why an accurate endpoint can hurt

Let idle and parked errors be x and y at a registered point. The original action error is |x − y|. Perfect idle release leaves |y|. For instance, if both endpoint errors are +0.1, correcting only the idle endpoint increases action error from zero to 0.1. This illustrates cancellation, without attributing it to a particular physical mechanism.

Across the longer split, the 37 improvements in neural action error outweighed the 47 increases. The other 44 nights stayed unchanged. Correcting just the five large longer residuals improved three nights and worsened two. These corrections use unavailable reference information. They test whether one observed failure is sufficient to explain the result. They are neither a deployable detector nor a proposal to leave inaccurate frost visible.
