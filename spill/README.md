# From a water history to a visible difference

Three questions connect these synthetic studies. They use separate samples. The bank histories did not supply the inputs for the frost comparisons.

## What needs to survive a time skip?

In [two empty ponds](ShoreResults.md), equal peak levels and equal overflow leave different moisture patterns. The time of the last wetting varies with height. Access matters too. In [five of 360 histories](GateResults.md), changing when a passage opened changed the final mark despite identical water levels and matching final geometry. With [uncertain terrain](DatumResults.md) only three histories retained a difference on every admissible terrain. A useful observation records which point received water and when.

## What can the material amplify?

In the [drying study](ResponseResults.md), tracking cancellation between network paths tightened bounds on the output change. For roughness, a direct bound from the formula did better still. In the [normal study](ChordResults.md), retaining the input multiplier reduced the largest centered bound from 0.483478 to 0.315968. Unit sphere geometry reduced it further to 0.312098. The largest sampled distance was 0.063144. An upper bound can improve while remaining far above anything measured.

## Which fit looks steadier?

The [pond comparison](../PAPER.md) crosses two weather orders with two update schedules. For each fit take wet-first minus dry-first roughness on each schedule. Measure how far that contrast moves between schedules by its RMS change across storm pairs. A model can be steady under this test while giving the wrong contrast.

* With [quadratic responses](RankingResults.md), the higher-weight fit had more drift throughout the tested family on all 164 pairs pooled. Omitting one pair from scoring allowed a reversal with continuous frost.
* With [one movable change of slope](HingeResults.md), the ranking could reverse even on all 164 pairs. On eight-bit frost the order held if the slope could only decrease.
* The [concavity protocol](ConcavityPlan.md) asks whether this last finding survives arbitrarily many decreases in slope. It holds secant slopes between 0.18 and 0.66. Each admissible response at the sampled frost values is a mixture of single-bend responses. Mean squared drift includes cross terms between them. An ordering at each bend separately cannot establish an ordering for all mixtures.
* The [eight-bit comparison](ConcavityResults.md) gave more drift at the higher weight for every curve in that family. The minimum was attained by a straight line of slope 0.18. This held with and without pair 30 in the score.
* In [five invented pairs](ThreeDrops.md), every mixture of two knot curves gives a positive difference. Equal weights on three curves give a negative difference. This example explains why the protocol allows an unresolved answer.

These tests address possible responses at fixed sites. They give no threshold for visibility and no evidence about a player's preferences.
