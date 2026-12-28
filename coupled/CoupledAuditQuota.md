# Balancing the four surface counts costs one extra switch for the neural comparison

[Design](CoupledAuditQuotaPlan.md) · [Certificates](coupled-audit-quota.txt) · [Search](coupled_audit_quota.py) · [Independent verification](test_coupled_audit_quota.py)

We kept 32 ordinary nights on each of the four registered surfaces. The [unrestricted comparison](CoupledAuditSwitch.md) needed 23 switches to make streaming less accurate than the coarse solver for neural roughness. Balance raised this minimum to **24 of 128**. For analytic roughness it remained **22**. A switch changes one paired night's reference from the two-second to the ten-second replay for both methods. The forecasts stay fixed.

| Predicted roughness | Best reversal score at 2 s | Best at 10 s | Upper bound just before reversal | Feasible reversal |
|---|---:|---:|---:|---:|
| Analytic | −0.00747238 | +0.00057929 | 21 switches, −0.00002797 | 22 switches, +0.00006818 |
| Neural | −0.00760535 | +0.00042121 | 23 switches, −0.00001085 | 24 switches, +0.00005409 |

Scores are streaming minus coarse mean absolute error in the roughness effect of idling relative to parking, rounded for display. Each row allows its own assignment. The neural two-second maximum matches the previous [balanced result](coupled-audit-surface.txt). We also computed the analytic maximum. The longer-night comparison cannot reverse even without balance.

## How to check minimality

Charge a nonnegative penalty p for each switch and maximize the resulting total over balanced assignments. Add pk to this optimum. This bounds any unpenalized total with at most k switches because it refunds at least the penalty actually charged. The table divides by 128. The upper bound only needs to exclude a positive score. A separate feasible assignment establishes a positive score at the next count.

For each archived block the assignment gives one surface digit per night in split order. Adjusted lists the switched positions in the penalized optimum and feasible lists the positions for the direct score. All indices start at zero. For uniform references the switch count is disabled. Prices are from the minimization of negative scores. Let U be the cost unit and d the denominator of the reduced fraction pU. The maximizing price equals the negative of the stored integer divided by Ud.

The verifier subtracts each maximizing price from the corresponding penalized score and takes the largest result per night. Adding back 32 copies of every price bounds all balanced assignments. Equality on every chosen edge certifies optimality. The positive witness is checked separately by direct summation.

The [archived differences](coupled-audit-switch-inputs.txt) store binary64 values as hexadecimal strings in two-second then ten-second order. Each reference lists surface digits 0 through 3 for roughness and one value for intensity. The [export](coupled_audit_switch_export.py) can be regenerated. Two numerical paths must agree with the archive within 10⁻¹² per cell. A mean changes by at most that much under this allowance, well below both certified margins. These selected examples describe numerical sensitivity on known synthetic pairs. They give no estimate of natural prevalence.

[One witness for both shaders](CoupledAuditJoint.md)
