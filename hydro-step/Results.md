# A balanced water budget can still overfill the soil

The smooth model **failed the physical screen**. It learned an hourly correction and respected the timing of the inputs. Over 640 simulated hours its largest water balance error was under 6 × 10⁻¹⁴ mm. Yet 18 hourly states or transfers violated a physical constraint. The largest excess above storage capacity before recharge was 0.1942 mm. Conserving the total does not ensure the right amount enters each store.

In a separate readout, the smooth model disagreed with a reference choice twice in 120 synthetic decisions. Both disagreements involved the same storm and starting soil with different groundwater levels. The fixed analytical update and a fitted control supplied with the exact threshold shape matched every reference choice. The [predeclared boundary rule](Boundary.md) makes the primary decision interpretation **inconclusive**. Keep the analytical update for this known law.

## What was tested

The [plan](Plan.md) specifies a warm cell with one-hour inputs, eight steps and an intake limit followed by a storage limit. The prior whole-day predictor could use afternoon rain to estimate noon soil. In this test the correction sees only the current step. A fixed tanh basis with eleven fitted coefficients predicts the part of potentially admissible rain rejected by the storage limit. A second fit uses just the known positive-part function. Both use 84 local examples from a specified law. The design matrices had full column rank. This learns a local constitutive relationship with the physical target supplied explicitly.

We paired four storms with their reversals at ten starting states. In six of 40 pairs the order changed whether a trip succeeded. These gave 18 of 120 forecast issues because each pair received three different weights. The reference chose 30 trips and had six probability ties, resolved by staying home. Each visit was feasible before sunset. A separate sunset equality was ineligible. Neither the proxy thresholds nor the storm frequencies represent observations of mushrooms.

## Water accounting

The first four error columns give mean absolute error in mm across all 80 paths and eight hours. Runoff and release are cumulative. The next two columns give the largest absolute mass discrepancy and largest pre-recharge capacity excess in mm. The last two count invalid hours and clipped corrections above the specified tolerance. All values retain the precision printed in the comparison.

| Model | Soil | Groundwater | Runoff | Release | Mass | Overfill | Invalid | Clipped |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| held | 4.382088306 | 3.303723523 | 1.49854392 | 0.3159949863 | 19 | 0 | 0 | 0 |
| uncapped | 0.7317223709 | 0.06345602585 | 0.7954189204 | 0.0002405236921 | 5.684341886e-14 | 8.864843437 | 82 | 0 |
| smooth | 0.04865879675 | 0.003591060863 | 0.05177677705 | 1.282958244e-05 | 5.684341886e-14 | 0.1941957909 | 18 | 504 |
| hinge | 8.178180355e-15 | 9.869882689e-15 | 5.967448757e-16 | 2.648727591e-15 | 4.263256415e-14 | 0 | 0 | 0 |
| analytical | 8.178180355e-15 | 9.869882689e-15 | 6.831341048e-16 | 2.648727591e-15 | 4.263256415e-14 | 0 | 0 | 0 |

Holding all stocks fixed loses incoming water, hence its large mass defect even though it triggered no separate validity violation. The uncapped control obeys the intake rate but omits the storage limit. Clipping the learned rejection to the available intake enforces neither storage capacity nor exact agreement with zero rejection when there is room for all the water. A clip count is not a count of invalid hours.

## Outing decisions

The same forward weights of 1/4, 1/2 and 3/4 define both the issued forecast and the conditional outcome law. Regret is the expected utility forgone per issue with payoffs of +1, −1 and zero for success, failure and staying home. Excess expected Brier score equals the squared difference of predicted and reference success probabilities. Family columns count wrong choices. The final column counts disagreements on the 96 issues with neither member near a reference threshold.

| Model | Wrong / 120 | Regret | Excess Brier | Light | Capacity | Bypass | Second burst | Away / 96 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| held | 34 | 9/40 | 39/160 | 6 | 6 | 10 | 12 | 30 |
| uncapped | 20 | 7/60 | 31/240 | 0 | 4 | 10 | 6 | 16 |
| smooth | 2 | 1/120 | 7/480 | 0 | 0 | 2 | 0 | 0 |
| hinge | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| analytical | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

The reference recorded 20 hours of rate rejection and 38 of capacity rejection. Its minimum threshold distance was zero. The initial upper bound on total admissible rain certified 12 paths at exact equality. Two more paths were near a cutoff. In total 24 issues involved a near path. The comparison counts every one of them.

## Where the two choices differed

This explanation is retrospective. Start with 50.4 mm of soil excess. A 15 mm pulse arrives first in one ordering, with 2 mm in hour seven. Of the initial pulse, 5 mm bypasses the intake. Another 1 mm cannot fit because 50.4 + 10 exceeds 59.4. Thus this ordering already exceeds the 5 mm runoff allowance.

In reverse order 2 mm arrives in hour two and 15 mm in hour eight. Write r = exp(−1/48). Before the final recharge, the uncapped soil amount is

    50.4 r⁷ + 2 r⁶ + 10.

All earlier amounts are at most 52.4 mm. Using 1−t ≤ exp(−t) ≤ 1/(1+t) for t ≥ 0 gives a final pre-recharge upper bound below 55.764 mm and a terminal lower bound of 53.5 mm after recharge. Thus the intake bypass of exactly 5 mm is the only runoff. The reverse path meets both inclusive criteria. The conclusion holds for both initial groundwater values.

The smooth fit assigned failure to both members. Its largest absolute error across any hour and coordinate was below 0.397 mm, much less than the reverse path's soil margin. The failed criterion therefore had to be predicted runoff above 5 mm. We cannot infer the size of that excess from the binary outcome alone. At forward weight 1/4, the reference success chance was 3/4 and the model gave zero. Staying home cost 1/2 unit at each groundwater level. Dividing by 120 gives 1/120 regret. The other two weights did not change the recommendation. Explaining an exact equality after the comparison does not remove the original attribution restriction.

## Checks and scope

Run `python3 -B hydro-step/check_hourly.py` from the repository root with NumPy installed. This calls [the comparison](compare.py) once and evaluates an independent cumulative overflow expression, the expected payoffs and the groundwater control on the same trajectories. The [high-precision ledger](oracle.py) and the second expression agreed within 10⁻⁹ mm. The [hourly models](hourly.py) passed the suffix-change, repeat and restart checks. A deliberately future-dependent control failed the prefix test as intended.

These structured cases share inputs, trajectories and deterministic outcomes. There are no independent weather or site holdouts, measured forecast errors or runtime comparisons. This pilot cannot establish a benefit from learned dynamics over the analytical solver, or a benefit for a player in a real outing.
