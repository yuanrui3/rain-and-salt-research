# A neural reversal always implies an analytic reversal under balance

[Plan](CoupledAuditNestingPlan.md) · [Certificate](coupled-audit-nesting.txt) · [Calculation](coupled_audit_nesting.py) · [Checks](test_coupled_audit_nesting.py)

Every assignment with 32 ordinary nights on each of the four surfaces gives a larger streaming minus coarse error gap under analytic shading than under neural shading. The reference is the ten-second replay throughout. Errors concern the signed effect of idling relative to parking on roughness. A positive gap favors the coarse solver.

Write A and N for the two gaps, analytic and neural. **The minimum of A − N is 0.000058656807** to the displayed precision. Therefore a positive N guarantees a positive A. This relation compares the two *differences* in errors. It cannot tell which shader has lower absolute error for either forecast.

The converse fails. At zero-based draw 891 of the [fixed shuffle](CoupledAuditUniform.md), A was +0.000004977651 and N was −0.000224778260. Both predictors saw the same surface assignment, orders and actions. The [two selected assignments](CoupledAuditCommon.md) show that both gaps can also be positive.

## What balance contributes

We subtract the archived gaps within each night and surface. For each surface subtract its stored price from the resulting costs, sum the least adjusted cost in each night and add back 32 copies of every price. This lower bound equals the total at the stored assignment. It certifies the minimum without enumerating all assignments. The verification replays the chosen labels with the original material functions. A per-entry discrepancy of at most 10⁻¹² changes the gap difference by at most twice that amount.

Without the count constraint the minimum falls to −0.000000769645. That value alone cannot establish a neural-only reversal. The relation between A and N when both are near zero is what matters.

[Removing the balance requirement](CoupledAuditFree.md)
