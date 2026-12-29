# What does a three-byte save need to remember?

A player checks a cooling pond twice, then returns eight minutes later. Does it matter whether the first check was at minute 8 or minute 16? In this constructed example, **all three material bytes at minute 24 agree across schedules, yet the schedules give different weather-order responses at minute 32.** A forecast on a fixed time grid gives a third answer.

This distinction matters for deciding what to save. A system trying to reproduce the coarse solver needs information beyond the three bytes. A system targeting the fixed reference can ignore the preview schedule in this example. Preserving the extra detail in the coarse result would preserve a numerical discrepancy.

## The observation

Two histories have the same initial state and exchange one wet and one dry event. Both then receive the same cooling for 32 minutes. The early schedule uses steps of 8, 16 and 8 minutes. The late schedule uses 16, 8 and 8. Both commit every step. The tables give coverage, linear thickness and frost bytes, in that order.

| Visit | Wet first, early | Wet first, late | Dry first, early | Dry first, late |
|---|---|---|---|---|
| First preview, at different times | (0,0,0) | (4,2,0) | (0,0,0) | (3,2,0) |
| Minute 24 | (15,5,0) | (15,5,0) | (14,5,0) | (14,5,0) |
| Minute 32 | (33,7,1) | (32,7,1) | (32,7,1) | (31,7,1) |

A minute-24 save containing both histories cannot identify the schedule from the packets, site, weather, initial heat, elapsed time, total duration, number of calls, unordered lengths or remaining time. All those inputs agree. Retaining the first preview's **coverage or thickness** would identify it here, even without a timestamp. So would retaining the exact current heat, the timestamp of the first preview or the length of the most recent call. Earlier frost alone would fail. All four first previews have the same default shading because frost is zero.

## The response

Subtract dry-first roughness from wet-first roughness at the same site, phase and material. Then compare early minus late. At minute 32 all four frost bytes are one. In the [material equations](../materials/ice.py), the correction depends on frost, site and phase. Coverage enters only through the multiplier. With g(C) the smoothstep of (C/255 − 0.04)/0.90, roughness is therefore

    0.09 + A g(C)/255,     0.18 ≤ A ≤ 0.66.

The same A applies to all four readings within a material. The bounds follow from clipping the roughness correction at ±1.5 and the outer clamp is inactive. The change in weather-order response is

    A [g(33) − 2g(32) + g(31)] / 255.

Both individual coverage shifts are one byte, yet the second difference is positive because g is strictly convex here. The early response exceeds the late response by between 6.5135 × 10⁻⁸ and 2.3883 × 10⁻⁷ for both the analytic and the learned equations. The [paper](../PAPER.md) defines signed drift as late minus early, so **signed drift is negative**. The result does not imply a change in normals or human visibility. Applying independent coefficient bounds to each reading would leave the sign unresolved.

Any deterministic predictor given just the common minute-24 information has to return one value for these two target contrasts. At least one absolute error must reach half their difference, greater than 3.2567 × 10⁻⁸. The same bound holds for equally weighted mean absolute error. The midpoint attains half the gap when both targets are known. A schedule bit could choose between two known outputs in this fixed example. This gives no general size for a save file.

## Change the target

Hold the entry heat of each history fixed and solve only the last 32 minutes on an independent clock. The ten-second grid, two-second grid and continuous solution all give these packets.

| Visit | Wet first | Dry first |
|---|---|---|
| Minute 24 | (16,5,0) | (15,5,0) |
| Minute 32 | (33,7,1) | (33,7,1) |

The reference roughness contrast at minute 32 is zero for each clock. Both coarse contrasts are positive, and the early one is larger. The three references agree on these codes despite differing freeze times. The two-schedule lower bound does not apply to predicting this common target. A constant zero contrast solves this particular reference comparison. This says nothing about predicting other weather.

Which schedule looks more accurate depends on the question. Under a shared readout, the early schedule is closer for each history's roughness but about 4.19% worse for their difference. The percentage uses the late absolute contrast error as its denominator. The reference contrast is zero, so a percentage relative to that reference would be undefined. The [error comparison](Ranking.md) proves the same ranking for nonflat unit normals and shows why the endpoint claim needs the shared readout.

**The mask matters.** The example uses each prediction's own coverage. The [training study](../penalties/Plan.md) supplies reference coverage to both schedules. Doing that here would replace all four coverage codes with 33. The frost codes already agree. Both schedules would then predict zero response even if the material still made an endpoint error.

The [control calculation](controls.py) uses the liquid affine map until the first frozen step, then a closed form for frozen depth and rime. For continuous cooling it uses the freezing delay log(1+bh/c)/b. The [independent check](test_controls.py) brackets the step at which freezing occurs with exact powers and bounds the continuous functions with alternating series. These controls change the common event only. Changing the integration rule for earlier events asks a different question.

## How the example was selected

We deliberately chose the incoming wet-first heat near a coverage threshold after examining related examples. No sample frequency follows from this construction. It uses an invented cell, with no measured ice, game engine capture or fitted-model performance estimate.

Use [the cell equations](../transition/cell.py) with offshore 0.05 and fetch 0.9. The first three events each last eight minutes. Set water to 2 °C, solar proxy to −0.1, cloud fraction to 0.5, wind to 1, relative humidity to 70% and extra frost to 0.05. The air temperature and precipitation input are (1, 0.1) for the shared prefix, (1.5, 0.5) for the wet event and (−3, 0) for the dry event. The common cooling event uses air −2.95 °C, water 1.1 °C, solar proxy −0.1, cloud fraction 0.01, wind 15, zero rain, humidity 65% and extra frost 0.04.

Let the constant cooling input be −c, x = 2/15 hours and X = cx. Set the wet-first entry heat to X + 0.004116. This offset places the two final wet-first depths on opposite sides of coverage code 32.5. Invert the three ten-second-grid liquid maps to find the single initial heat, approximately 0.17685120119307424 mm ice equivalent, with zero rime. Each map has the form q + (h−q)(1+b/360)⁻⁴⁸ with q = a/b. Both histories stay liquid throughout these three events.

At common entry, X < h < 2X for both orders. The short first step leaves liquid and the long first step freezes the site. Substituting into the [reflected steps](../reachable/Reflection.md) gives minute-24 depths 2X−(h−X)/(1+bx) and 3X−h, respectively. Both gain X in the last step. [Packing](../shelter/check.py) can reveal a pre-existing gap even when it did not grow.

To recover the offset, let τ be the depth for which 255 smoothstep(τ/1.25) = 32.5. Write h = X + δ. The two terminal wet-first depths fall on opposite sides of τ when 3X−τ < δ < (1+bx)(3X−τ). We took the midpoint and rounded it to six decimal places. The example is sensitive to nearby changes. It does not estimate how often a player would encounter this discrepancy.

From this directory run Python with assertions enabled on witness.py, controls.py, test_controls.py and test_note.py. The calculations concern mathematical outputs. No numerical agreement with a GPU or real-world calibration is assumed.
