# Can two bounded slopes preserve the diffuse signal?

The [diffuse comparison](OffsetLightResults.md) found that storing three eight-bit components introduced more error than the measured change in contrast. Test one format family on the same data. Freeze before evaluating any slope codes on fitted branches. This is a retrospective engineering test, with no held-out generalization or visibility claim.

## Fixed domain and guarantee

The synthetic surface shaders form directions by normalizing (x,y,1). The film depth lies in [0,1] and each signed residual is clipped to ±1.5 before scaling by depth and 0.14. Thus |x| and |y| are at most 0.21 for both the neural and analytic shaders. Fix the larger interval [−1/4,1/4] for each slope. Recover slopes by dividing each transverse normal component by the positive vertical component. Reject out-of-domain inputs. A constant-normal control has both slopes zero.

For b bits per slope use M = 2^(b−1) − 1. Round 4M times the slope to nearest integer, breaking exact ties away from zero. Treat input binary64 components as exact rationals before division. Store each result plus M in b bits, leaving the all-ones code unused. Pack x in the high b bits and y in the low b bits. Decode by dividing each signed result by 4M and normalizing (x,y,1).

Each slope changes by at most 1/(8M). The derivative of normalization at v is the orthogonal tangent projection divided by ‖v‖. The entire segment between the two lifted vectors has vertical coordinate one and norm at least one. Integration bounds the direction error by √2/(8M). Projection onto a unit lamp and clamping to nonnegative values cannot enlarge it. The four signed branches give a worst-case absolute error of √2/(2M) per site and lamp, also bounding RMS. This argument assumes exact reconstruction arithmetic. Allow 10⁻¹² numerical tolerance in checks.

At b = 11 this bound is below 0.000692, smaller than the two previously reported neural RMS signals. The bound therefore predicts the 22-bit outcome before scoring. The bound for b = 8 is inconclusive. No bound here shows minimal bit width.

## Comparison

Reuse the [lighting protocol](OffsetLightPlan.md) in full, with both evaluators, both orders, all original sites and three materials. Reproduce its published report first. Compare b = 8 (two bytes), b = 11 (22 payload bits) and b = 12 (three bytes). No adaptive ranges. Primary success requires RMS(Q−D) below RMS(D) by more than 10⁻¹² in both orders for the neural material at b = 8. Keep failures. Report analytic and linear controls and both higher precisions separately. A tightly packed stream is needed for 22 bits to save space over three bytes. No engine bandwidth or file-size inference.

For every row print minimum lamp margin, RMS signal, decoded RMS, RMS error, upper bound and maximum Euclidean error of the four-branch contrast vector to twelve decimals. Check this maximum against the bound, each branch against its individual bound and every decoded normal for unit length. Require exact zero at the pole. Use the eight-lamp direct quadrature and the same reversal, mask and cancellation checks. Require agreement with independent integer ratio rounding and a scalar decode, plus a bit packing round trip. Stop on disagreement within an evaluator. Report both evaluators, count code differences and note decision differences. Decide before rounding on the primary evaluator. Run `python contact/test_offset_slope.py` for synthetic controls.
