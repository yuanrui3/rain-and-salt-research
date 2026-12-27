# Only one of the five examples survived either schedule alone

An ice prediction can become steadier and more accurate while its surface shading becomes less stable and less accurate. Our [earlier comparison](AccuracyTransfer.md) found five such examples in 164 synthetic storm pairs when we averaged errors over two update schedules. **One pair retained all six directions for every weighting of those schedules.** In another of the five, neither schedule by itself gave all six directions. Averaging the errors made them coincide.

## What changes when we move the weight?

Compare the higher interaction weight in training with the lower weight. Require less drift in the thickness contrast and more drift in both the roughness and normal contrasts. Drift always compares an early update with a late update. We vary only how we weight errors against the fixed reference. Even at an endpoint we need both schedules to compute drift.

In each storm require lower thickness contrast error and higher contrast error in both shading channels. Use the same early weight p in all three errors. A change must clear the original absolute tie band of 10⁻⁹ in the channel’s own units. For each requirement, choose the sign so a positive difference favours that direction. If the signed late and early differences are a and b, the test is

    a + p (b − a) > 10⁻⁹,    0 ≤ p ≤ 1.

Each inequality holds throughout if it holds at both endpoints. To ask if any weight works, intersect the three allowed ranges. A contact at just one excluded boundary cannot pass. The allowable weights may differ between storms.

| Material | Coverage | Late alone | Equal | Early alone | Every weight | Some weight | Interior only | Every weight among original five |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Neural | Reference | 3 | 5 | 2 | 1 | 5 | 1 | 1 |
| Neural | Predicted | 4 | 5 | 2 | 1 | 6 | 1 | 1 |
| Analytic | Reference | 3 | 5 | 2 | 1 | 5 | 1 | 1 |
| Analytic | Predicted | 4 | 5 | 2 | 1 | 6 | 1 | 1 |

The first row is primary. The late and early sets share one pair, so together they cover four of the five. With predicted coverage six pairs pass for some weight, even though only five pass with equal weights. The [equal-weight comparison](Membership.md) already checked that the same five pairs qualified across configurations. The new endpoint counts alone cannot establish identical membership across materials. A [storm-by-storm check](TimingIdentity.md) identifies the overlap.

## Which accuracy requirements failed?

Within the original five, the late schedule alone failed the thickness requirement once, the roughness requirement once and the normal requirement once. The early schedule alone failed them zero, three and three times respectively. These counts overlap. Each of the four configurations gave those same failure totals on the fixed five.

The [retrospective design](TimingMixPlan.md) leaves folds, predictions, coverage choices, 16 sites, byte frost and the analytic target unchanged. Run `python -B penalties/test_timing_mix.py`. The [reader](timing_mix.py) reconciles the earlier table and checks every equal-weight decision on one training replay. It recomputes site errors from separate weather histories, then checks the strict interval calculation by testing breakpoints and intervening cells with exact fractions of the stored floating-point differences. [Tests](test_timing_mix.py) include incompatible channels and equality at a boundary.

One example in the reused training data survives every weighting of the two measured schedules. It gives no frequency in new storms, guarantee for other update times or evidence of perceptible flicker.
