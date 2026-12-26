# The last shared film vanished before the stamp did

[Design](Plan.md) · [Replay and scoring](compare.py) · [Independent reference](reference.py) · [All errors](results.txt) · [Contact, retention and recovery](Clocks.md)

**At 12 seconds the unstamped plane was clear, while 56 of 221 sites on the stamped plane still carried film.** A score restricted to sites with film in both branches would have no observations. It would exclude every remaining effect of the action.

![At eight seconds 119 sites still carry film in both branches. The number falls to 56 at ten seconds and zero at twelve, when 56 sites still carry film on the stamped plane alone. Both planes clear at fourteen seconds.](support.svg)

We compared stamping at 3 seconds with omitting the stamp. The wash always occurred at 7 seconds. The earlier [event order comparison](../footprint/README.md) varied when the wash happened. Here both branches have the same removal history. The record of the stamp remains in memory after complete film removal at 14 seconds. Evicting that record at 16 seconds changes no film values.

In a [return after hidden drying](ReturnResults.md), both wet-area maps together distinguished only four groups of losses. Clearing dry cells while leaving other depths unchanged increased the error in the signed stamp effect.

## What was lost by dropping the action?

We used the same fixed 17 × 13 grid throughout. Each cell in the diagram shows whether film is present. A shared cell may still have different thicknesses in the two branches. The report labels unequal support as `edge`, including the entire interior of a surviving mark when the other branch is clear.

| Time | Sites with different thickness | Sites wet in both | Wet only after stamping | Mean signed effect over all sites, mm |
|---|---:|---:|---:|---:|
| 3 s | 73 | 119 | 30 | 0.165158 |
| 8 s | 73 | 119 | 30 | 0.118778 |
| 10 s | 73 | 56 | 54 | 0.101810 |
| 12 s | 56 | 0 | 56 | 0.071267 |
| 13 s | 56 | 0 | 56 | 0.055430 |
| 14 s | 0 | 0 | 0 | 0 |

At 12 seconds, 24 sites retained 0.125 mm, 13 retained 0.25 mm and 19 retained 0.5 mm. Their sum divided by 221 gives 0.071267 mm. A model that always predicts the unstamped state gets one branch right. Its endpoint MAE over both branches is 0.035633 mm. Its error in the signed action response is twice as large because it predicts no difference anywhere.

## What reached the material?

Each row compares the predicted change between branches to the change in an analytic material at the same UV coordinates. The normal error is the length of the difference between the two signed vector changes. Smaller errors indicate closer agreement with this synthetic target. All methods use the true branch masks. The first four also use the correct film amount in the external multiplier.

| Method at 12 s | Roughness error, all 221 | Normal error, all 221 | Roughness error, 56 unequal sites | Normal error, 56 unequal sites |
|---|---:|---:|---:|---:|
| Neural | 0.000067 | 0.000117 | 0.000264 | 0.000460 |
| Fitted table | 0.000005 | 0.000080 | 0.000019 | 0.000317 |
| Neural with internal state fixed | 0.000727 | 0.000340 | 0.002868 | 0.001342 |
| Base envelope | 0.005471 | 0.004118 | 0.021592 | 0.016253 |
| Neural with contact omitted | 0.029498 | 0.004118 | 0.116410 | 0.016253 |

The [fitted table](../lookup/README.md) had lower errors than the network here. It exploits knowledge of the analytic material family. The base envelope has flat normals and varying roughness. Omitting contact also predicted zero normal change, which explains the matching normal errors. When the model drops contact, the positive mask on the stamped branch alone cannot restore thickness because the external multiplier is mask times film amount.

On the same 19 affected sites carrying film in both branches at both 8 and 10 seconds, neural roughness response error fell from 0.000648 to 0.000504 and normal response error from 0.001219 to 0.000915. The shared set has no continuation to the 12-second measurement. The report marks unavailable comparisons as `NA`.

The [follow-up](CohortResults.md) found a reversal in **seven of ten method and channel combinations**. Their errors rose when measured on the jointly wet sites at each time, yet fell when measured on either fixed set of sites. Both fixed sets gave the same direction in all ten comparisons. Under all three scoring rules, normal error fell for the network with its internal input fixed and rose for the base and omitted-action controls.

For example, on the 56 sites still jointly wet at 10 s, the network’s mean normal error fell by 0.000103. Restricting the earlier measurement from 119 sites to those same 56 raised the earlier mean by 0.000121. Together these give the apparent increase of 0.000018. The [protocol](Cohort.md) specifies both ways to split the change. These ten summaries share the same replay and cannot estimate how often this happens elsewhere.

## Checks and scope

From the repository root run `python -B contact/compare.py`. Run `python -B contact/figure.py` to write the [diagram](support.svg) to standard output. The exact replay agreed with an integer spatial formula and the record flag across 72 checks covering nine times, two branches and four subdivisions. A scalar wave calculation checked the analytic target. Weighting the three support classes by site count recovered the full action error.

The fixture imposes a film deposit and removal on an unobstructed plane. It tests a measurement rule on one constructed contact history. It contains no measured foot pressure, observed weather, learned state transition, occlusion, engine capture or perceptual comparison. Thickness in millimetres supplies the numerical input to an invented shader. The errors have no calibrated interpretation for natural ice or soil.
