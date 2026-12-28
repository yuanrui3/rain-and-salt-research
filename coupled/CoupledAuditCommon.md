# Both comparisons can reverse with one common reference

[Design](CoupledAuditCommonPlan.md) · [Scores](coupled-audit-common.txt) · [Replay](coupled_audit_common.py) · [Checks](test_coupled_audit_common.py)

**Yes, even when every night uses the ten-second replay.** The [shuffle](CoupledAuditUniform.md) had zero joint reversals in 32,768 draws. Both previously selected [balanced assignments](CoupledAuditQuota.md) reverse the two comparisons together.

| Surface assignment chosen for | Analytic roughness | Neural roughness |
|---|---:|---:|
| Largest analytic gap | +0.00057929 | +0.00040155 |
| Largest neural gap | +0.00056664 | +0.00042121 |

Each row uses one surface assignment across both forecasts and both shaders. Each of four surfaces receives 32 ordinary nights. Both orders, both decisions and all 64 registered sample points stay together. Entries are streaming minus coarse mean absolute error in the roughness effect of idling relative to parking. Positive values favor the coarse solver.

The [24-switch minimum](CoupledAuditJoint.md) asks how few nights must change references starting from two seconds. The present test changes all 128 and asks whether one uniform reference can suffice. It can. The original assignment still favors streaming under either reference. Neither selected example measures how frequently such a reversal arises in a real environment.

[Which reversal implies the other under balance?](CoupledAuditNesting.md)
