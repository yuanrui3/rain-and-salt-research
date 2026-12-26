# A common depth error disappeared from the stamp contrast

The [replay](WashTransferResults.md) **failed the zero-mismatch requirement**. At seven seconds the [original scalar helper](../footprint/replay.py) exceeded the archive by exactly 0.0625 mm at all 221 sites, in both orders and both branches. That accounts for all 884 mismatches in 6,188 direct helper checks. The first mismatch was stamp-first order, stamp omitted, at (−8, −6). The archive gave zero and the helper gave 0.0625 mm.

The helper subtracts (time − 8)/16 mm before clearing. At seven seconds this adds 1/16 mm. The vector replay starts drying only after eight seconds. The original footprint study called this helper at 8, 10, 14 and 16 seconds. Our [protocol](WashTransferPlan.md) extended its use to the second event at seven seconds. The discrepancy is specific to that extension in this test.

The first report generator incorrectly declared success because it checked the gated scalar and vector rows but omitted the original helper from its verdict. The independent audit rejected that report. We corrected the verdict to include all three depth comparisons. Every numerical row is unchanged. We retained the original helper and its failed comparison. The current audit checks that the failure reproduces.

## Why the signed contrast still agreed

The same offset appeared with and without stamping, so subtraction canceled it at every site. An otherwise dry cell could therefore gain film in both branches without changing this score. In a [separate diagnostic](test_wash_failure.py) we directly compared the original helper to the vector replay and recomputed the seven-second event sequence in units of 1/32 mm. This check uses no archive code. The independent event calculation agreed with the vector replay.

The archive matched all 31,824 vector depths. Repeated time partitions reuse the same histories. The 2,036,736 exact integer checks establish consistency with the discrete update rule. They cannot establish exact real division. A single wash of an odd number of units lost 0.03125 mm in the control.

Run `python contact/test_wash_failure.py` and `python contact/wash_transfer_audit.py` to verify the discrepancy and published counts.

The [material comparison protocol](OffsetMaterialPlan.md) asks whether this cancellation survives nonlinear shading.

## Why shading can expose the discrepancy

Write F for one site's depth-to-material function, d for the unstamped depth, a for the depth added by the stamp and b for the common offset. The change in stamp contrast is

    F(d+a+b) − F(d+b) − F(d+a) + F(d).

Every affine F gives zero. A nonlinear F can give a different increment at the shifted depth. In the [material results](OffsetMaterialResults.md), both the analytic and neural materials changed in both channels at all 73 stamped sites in each order. This includes the 30 sites that were dry without stamping and the 43 where both branches were already wet. Changes therefore extend beyond sites where the offset changes the wet mask. No changes above tolerance occurred outside the stamp. The linear control canceled throughout.

The [stored code protocol](OffsetCodesPlan.md) tests how rounding changes this conclusion and includes a linear control for rounding effects. See the [stored results](OffsetCodesResults.md) and [decimal tie diagnostic](OffsetTie.md).
