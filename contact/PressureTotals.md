# Can we tell how often a loaded contact caused no indentation?

A loaded contact need not cross the deformation threshold. In the [isolated pilot](PilotResults.md), load used a force threshold of 0.00001 N. Plastic indentation started only above 1,000 Pa of projected pressure, equivalent to 1.6 N at the nominal area. Knowing that load occurred on 843 ticks leaves a substantial ambiguity.

This retrospective audit uses the published rounded summaries and the nominal-area recurrence. It neither reads the private logs nor repeats the solver experiment. Under the assumptions below, **at least one loaded tick was below the deformation threshold**. The summaries alone permit anywhere from 1 through 812 such ticks in a pressure sequence. The examples establish arithmetic compatibility only. The slider dynamics may exclude some or most of them.

## What the totals tell us

Write Pᵢ for loaded force divided by 0.0016 m². Assume the [stipulated update](PilotPlan.md), initial depth zero and no cap activation. With one millisecond per tick, depth in micrometres is 0.0001 times the sum of positive excesses above 1,000 Pa. The total pressure deficit over loaded ticks is therefore

    Σ max(1000 − Pᵢ, 0) = 10000 × depth + 1000 × 843 − Σ Pᵢ.

Each pressure sum counts one value per tick. If all impulse came from the loaded ticks and the printed numbers were exact, the pressure sum would be 4.706707 / 0.0000016 and the deficit would be 338.125 Pa summed over ticks. This deficit distinguishes the clipped update from subtracting the yield pressure after summation.

For a conservative check, allow ±0.001 µm in final depth, ±0.000001 N s in total impulse and ±1 Pa in peak pressure around 70,237 Pa. These are explicit sensitivity allowances around the printed numbers, not confidence intervals. Use the nominal-area cumulative recurrence, rather than accumulating independent errors in each update. Assume unloaded ticks have net reaction at most 0.00001 N and each contact point contributes at least −0.000001 N. Even assigning all 6,752 reported manifold points to one run gives a lower bound of −0.000006752 N s on unloaded impulse. At most 3,157 unloaded ticks give an upper bound of 0.00003157 N s. Subtract this range from total impulse before converting to a loaded pressure sum.

The deficit then lies between 323.28 and 368.48125 Pa summed over ticks. In particular it is positive. At least 31 ticks must also exceed the threshold, because even 30 contributions at the allowed maximum fall short of the minimum total excess. This leaves at most 812 ticks below threshold. The calculation would need revisiting if nominal area varied, the depth reached the cap, or a recovery term entered the recurrence.

## Why the interval is wide

Use the printed values exactly and zero unloaded force. For each k from 1 through 812 give k loaded ticks pressure 1000 − 338.125/k Pa. Assign one other tick the printed peak. Share the remaining required positive excess equally over the other 842−k ticks, adding the threshold to each. Each constructed tick passes the force threshold. All sequences have identical impulse, peak, final depth and loaded count. They can use the same loaded positions because this prescribed-pressure calculation is insensitive to order. It makes no claim about reproducing trajectories or manifold records.

The [exact checks](test_pressure_totals.py) reconstruct every example and check both bounds. To recover the count from an actual run, record the number of loaded ticks whose projected pressure falls below the threshold. For final depth alone the [positive excess sum](PressureBounds.md) suffices in this model.

A [retrospective check of the individual pressures](PressureAudit.md) resolves the count for this numerical pilot and measures the effect of averaging before thresholding.
