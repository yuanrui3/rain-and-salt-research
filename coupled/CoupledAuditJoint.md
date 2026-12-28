# The same 24 switches reverse both roughness comparisons

[Design](CoupledAuditJointPlan.md) · [Scores](coupled-audit-joint.txt) · [Calculation](coupled_audit_joint.py) · [Direct endpoint replay](test_coupled_audit_joint.py)

**24 of the 128 ordinary nights suffice, and fewer cannot work.** Start with two-second numerical targets. Assign 32 nights to each of four surfaces and switch selected nights to ten-second targets. Use the same assignment and reference choices for both shaders. Each night keeps both weather orders, both decisions and the same 64 points together.

| Assignment chosen for | Nights switched | Analytic roughness | Neural roughness |
|---|---:|---:|---:|
| Analytic comparison | 22 | +0.00006818 | −0.00009889 |
| Neural comparison | 24 | +0.00019134 | +0.00005409 |

Positive means the streaming predictor has greater mean absolute error than the coarse solver for the effect of idling instead of parking. The first assignment reverses only the analytic comparison. The second reverses both. The [independent upper bound](CoupledAuditQuota.md) excludes a neural reversal with 23 or fewer switches, which also excludes a joint reversal.

This requires choosing surfaces as well as references. Under the original surface assignment neither comparison can reverse by switching references alone. Under any allowed assignment the scalar intensity comparison still favors streaming on these ordinary nights. These distinctions matter when interpreting a material score as evidence of state accuracy. The construction uses previously examined synthetic nights and deliberately selected conditions. It does not change the original ranking on the original inputs.

[Uniform references under balanced shuffles](CoupledAuditUniform.md)
