# What does the interaction miss?

Adding an arrival frost reading improved all three reported scalar errors. Yet **more of the error in the defrost response disappeared when we subtracted one weather order from the other**. We can recover that amount from published means alone.

## A worked example

On a synthetic night let the true effects of idling relative to parking be −0.4 and −0.2 under rain first and cold first. A forecast of −0.3 and −0.1 gets the difference of effects exactly right at −0.2. It still understates the amount removed by 0.1 in each history.

For signed errors x and y define c(x,y) as the smaller absolute error when both have the same strict sign, and zero otherwise. In the example c is 0.1. For opposite signs subtraction adds magnitudes. For matching signs it removes twice the smaller magnitude. Thus

    |x| + |y| = |x − y| + 2 c(x,y).

Apply this first to errors in the two endpoints (idle and park) within each order, then to errors in the two action responses across orders. Write E, A and I for mean absolute errors in the endpoints, action responses and interaction. Average equally over all nights and over the available two actions and two orders at each relevant stage. Then

* E − A/2 is mean c across idle and park, averaged over both orders.
* A − I/2 is mean c across the two action errors, averaged over nights.

These are magnitudes in unitless frost. They give neither the frequency of matching signs nor the direction of bias. An error of zero in one branch contributes zero overlap. The calculation requires paired scalar errors on the same nights with the same weights. It does not apply directly to angles, vector distances or separately filtered samples.

## What changes for a shading normal?

The scalar formula above uses absolute errors. For a normal, form a vector by subtracting the parked normal from the normal after defrost. Compare that change with the reference change in each order. Call the two error vectors x and y. The action loss averages their squared lengths. The interaction loss is the squared length of x−y.

![Two invented rotations of unit normals show opposite rankings for action and interaction.](normal_actions.svg)

In this example a normal at angle θ has coordinates (sin θ, 0, cos θ). Both predictors start correctly at −12° after rain first and −8° after cold first. Both true endpoints after defrost are vertical. The first predictor overshoots by 6° in both orders. Subtracting the errors cancels the entire mistake. The second misses by only 2° in each order, but in opposite directions. It wins on the individual responses and loses on the interaction.

The [synthetic tile results](../texture/ResponseResults.md) report these losses separately. The angles in the drawing are illustrative. The experiment does not establish that a player would see the difference.

## What the archived scores imply

We used the [overall rows](../chronology/results.txt) from the [four-fold training comparison](../chronology/README.md), including unresolved signs. Both models receive weather and order. Combined adds four bits of arrival frost. Each replay uses the same 512 nights. This is a retrospective calculation.

| Replay | Predictor | Endpoint E | Action A | Interaction I | Across actions E − A/2 | Across orders A − I/2 |
|---|---|---:|---:|---:|---:|---:|
| 2 s | WeatherFlag | 0.097440 | 0.168704 | 0.301432 | 0.013088 | 0.017988 |
| 2 s | Combined | 0.068325 | 0.115585 | 0.190642 | 0.010532 | 0.020264 |
| 10 s | WeatherFlag | 0.099142 | 0.170885 | 0.308931 | 0.013699 | 0.016419 |
| 10 s | Combined | 0.070229 | 0.119837 | 0.198735 | 0.010310 | 0.020469 |

At both replay steps the overlap across actions fell while the overlap across orders rose. An improved interaction score alone would miss this change. The two steps reuse histories and cannot count as independent replications. No significance test was planned for this quantity.

## Which part of the error comes from forgetting the weather order?

A separate [storage experiment](../memory/RadiusResults.md) asks what happens if the arrival byte is the only clue to order. In the two-second replay, 121 of 512 synthetic training pairs shared that byte. For each collision, imagine an oracle that knows both true defrost responses but must give the same forecast for both histories.

Allow the oracle to report any joint change in frost and roughness. The midpoint minimizes its larger error across the two histories. That error averages **0.15135** over collisions. Now require the oracle to choose one parked and one idling frost value and derive roughness through the analytic material. The midpoint becomes [impossible](../memory/ChordResults.md), yet the average extra error is **at most 0.0000096**. The ten-second replay gives **0.18171** and **at most 0.0000132**, respectively.

For this oracle the lost distinction between histories accounts for almost all the error. A forecast that receives order directly escapes that constraint. These distances combine frost and roughness, so they cannot be compared numerically with the scalar errors above.

## What to retain on a return visit

These checks concern distinct synthetic experiments. None establishes a visible effect in a game capture.

| Question | Observation to keep | Failure in the archive |
|---|---|---|
| Did an effect survive the time away? | A verified hit and miss, independent readings at the same site and repeat measurements after return. | In the [contact check](../contact/Evidence.md), the record vanished at 6 s. The effect remained resolved at 8 s. Stopping at 10 s left its disappearance unconfirmed. |
| Did each branch recover? | Both absolute levels alongside their signed difference. | Adding 40 µm to both contact levels changed all seven readings per branch after eviction, including the eviction sample. All seven differences stayed correct. |
| Did the model leave frost after clearing? | A control with zero frost in both reference replays, scored per branch. | The [exploratory diagnostic](../coupled/melt.txt) found stream predictions above 0.20 in 6 of 97 clear ordinary branches and 5 of 84 clear longer branches. Each count concerns the idle endpoint alone. |
| Did improved shading indicate improved physics? | Fixed predicted states and a separate analytic shading control. | In [six of eight normal comparisons](../cancellation/README.md), switching materials reduced mean squared interaction error. Mean distance rose in all eight with the state forecast held fixed. |

A single resolved paired reading on return establishes a difference at that instant. It cannot exclude disappearance and recurrence during the gap. Bracketing a loss requires a declared observation schedule, resolution and follow-up rule. A claim about visibility additionally needs observations of the rendered surface.

Run `python article/test_action.py` with NumPy and assertions enabled. The check computes overlap directly on paired training predictions, compares the means with both formulas to within 10⁻⁹, and verifies the displayed rounding and control counts.
