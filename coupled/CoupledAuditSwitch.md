# Does changing the numerical reference change the winner?

[Plan](CoupledAuditSwitchPlan.md) · [All results](coupled-audit-switch.txt) · [Calculation](coupled_audit_switch.py) · [Independent checks](test_coupled_audit_switch.py)

**The longer-night deficit survives every choice tested. The ordinary-night advantage can disappear when both the surface assignment and the reference change.** This compares streaming with the coarse solver on predicting the effect of idling instead of parking. Both forecasts remain fixed. We change how they are judged.

The [previous bound](CoupledAuditTransfer.md) used the two-second replay. Now each night can instead use the ten-second replay for both orders, both actions and all points. Each forecast and its target share one of the four existing surface and grid combinations. We permit unequal numbers on each surface. These are worst cases, without any claim about how frequently they occur.

| Nights | Scored response | Original surfaces, 2 s | Original surfaces, 10 s | Range allowing both choices per night |
|---|---|---:|---:|---:|
| Ordinary | Intensity | −0.020045 | −0.001705 | −0.020047 to −0.001703 |
| Ordinary | Analytic roughness | −0.008274 | −0.000179 | −0.009436 to +0.000587 |
| Ordinary | Neural roughness | −0.008450 | −0.000388 | −0.009658 to +0.000461 |
| Longer | Intensity | +0.013048 | +0.022750 | +0.013048 to +0.022750 |
| Longer | Analytic roughness | +0.007294 | +0.011587 | +0.006431 to +0.012604 |
| Longer | Neural roughness | +0.007204 | +0.011479 | +0.006334 to +0.012548 |

Entries are streaming minus coarse mean absolute error in the signed contrast. Negative favors streaming. Roughness targets always use analytic shading. Intensity has no surface dependence.

## Which choices matter together?

With the original surfaces, even selecting the reference separately for each night cannot reverse any of the six comparisons. With two-second references throughout, even choosing surfaces separately cannot reverse one. But with ten-second references throughout, the ordinary neural comparison ranges from −0.001522 to +0.000459 across assignments.

Starting from two seconds, **23 of 128** ordinary nights must switch for any assignment to reverse the neural comparison. The analogous minimum for analytic roughness is **22**. No subset forces a reversal for every assignment. The error in intensity alone still favors streaming throughout the ordinary split. The sign change therefore does not require a learned shader, and cannot be read off the intensity ranking alone.

## Reproducing the thresholds

Orient each gap so the starting margin is positive. For each reference take the minimum over surfaces to allow a helpful assignment, or the maximum to require reversal under every assignment. The original assignment uses the recorded surface. With independent surface choices the reduced costs add across nights. At a given switch count choose the largest reductions first. An independent check optimizes every count by dynamic programming.

In the results, 2s and 10s rows give the original, minimum and maximum scores. Mixed rows give both unrestricted extremes. Fixed, some and every rows give the first strict reversal count, preceding margin, resulting margin and switched indices. With no reversal the last two fields give the best margin and one minimizing subset. All margins use the oriented sign. Indices start at zero within each split.

Both replays are synthetic. The [frozen exports](../DATA.md) omit the simulator state needed to isolate integration errors during the final three minutes. This study measures dependence on the chosen reference, without treating either replay as ground truth or the range as a physical uncertainty interval.

[Requiring balanced surface counts](CoupledAuditQuota.md)
