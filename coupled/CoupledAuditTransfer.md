# Does the shader explain the reversal on longer nights?

[Plan](CoupledAuditTransferPlan.md) · [Results](coupled-audit-transfer.txt) · [Calculation](coupled_audit_transfer.py) · [Independent scoring](test_coupled_audit_transfer.py)

Replacing the neural shader with the analytic shader left the same split between ordinary and longer nights. Streaming predicted the effect of idling more accurately than the coarse solver on ordinary nights and less accurately on longer nights. This held even when we chose the most favorable of the four surfaces separately for each night.

We measured the absolute error in idle minus parked roughness at each registered point against the analytic shader driven by finer state. Each entry below is a mean error difference, streaming minus coarse. Negative values favor streaming. The first two columns use the original surface assignment. The last column allows any shared assignment and adverse changes in the predicted contrasts as large as those measured between the two shaders.

| Nights | Analytic | Neural | Bound closest to zero |
|---|---:|---:|---:|
| Ordinary | −0.008274 | −0.008450 | ≤ −0.006181 |
| Longer | +0.007294 | +0.007204 | ≥ +0.005471 |

Bounds are rounded toward zero to six decimals. For each night and surface, let D be the difference under analytic shading. Changing a predicted contrast by δ can change its absolute error by at most |δ|. Sum these magnitudes for both predictors and average over points and orders to obtain B. The neural difference lies between D−B and D+B. On longer nights, taking the smallest D−B across surfaces before averaging over nights gives 0.005471933271. The corresponding maximum of D+B on ordinary nights gives −0.006181636026.

Individual rankings can still change. Switching shaders flipped 3 of 512 ordinary night and surface combinations and 0 of 512 longer combinations, with no ties. These combinations reuse nights. The bounds condition on the measured shader differences and the fixed synthetic inputs. They do not establish performance on new nights or identify the mechanism behind the state error.

[Uniform and mixed numerical references](CoupledAuditSwitch.md)
