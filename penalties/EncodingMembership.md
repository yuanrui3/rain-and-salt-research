# Which storms still qualify before frost is rounded?

**Only two of the original five storm pairs still qualified in all four conditions when we removed frost rounding from both the predictions and the target.** Two other pairs joined them. With the neural material and reference coverage alone, the count stayed at five even though three members changed.

A storm qualifies if a higher training penalty makes the predicted thickness contrast between weather histories both steadier and more accurate, while making the roughness and normal contrasts both less steady and less accurate. We previously found the [same five storms](Membership.md) under two materials crossed with two sources of ice coverage. All four comparisons used eight-bit frost.

## Separating input precision from the scoring target

We kept the same physical predictions for 164 synthetic pairs and the same 16 registered sites. We changed the precision of the frost fraction before shading. The byte version rounds to the nearest multiple of 1/255. The continuous version uses the value before that step. The separate coverage codes remain unchanged. We also varied frost precision on the reference side, which always uses the analytic material and ten-second physical replay.

Each cell gives **total qualifying / retained from the original five / newly qualifying**. Reference and predicted refer to the source of coverage. All four requires the same storm in every column. Any counts each distinct storm once.

| Prediction | Target | Neural, reference | Neural, predicted | Analytic, reference | Analytic, predicted | All four | Any |
|---|---|---|---|---|---|---|---|
| Byte | Byte | 5/5/0 | 5/5/0 | 5/5/0 | 5/5/0 | 5/5/0 | 5/5/0 |
| Byte | Continuous | 3/3/0 | 4/3/1 | 3/3/0 | 4/3/1 | 3/3/0 | 4/3/1 |
| Continuous | Byte | 5/1/4 | 4/1/3 | 5/1/4 | 4/1/3 | 4/1/3 | 5/1/4 |
| Continuous | Continuous | 5/2/3 | 4/2/2 | 5/2/3 | 4/2/2 | 4/2/2 | 5/2/3 |

Changing the target alone removed two of the original five from the intersection. The physical results and both shading drifts stayed fixed for every storm in that comparison. Only the two shading errors could change. Conversely, changing prediction precision alone removed four of the original five and added three. These two losses cannot be added to predict the result of changing both.

The target represents a choice about what the simulator should reproduce. One choice includes rounding at the reference surface. The other asks for agreement with a surface before rounding. Neither establishes the appearance of measured ice.

[Reducing the reference step from ten to two seconds](ReferenceMembership.md) changed some error directions but preserved membership in all eight comparisons with matching precision.

## Checks

The [retrospective design](EncodingMembershipPlan.md) keeps the [six original comparisons](AccuracyTransfer.md) and their absolute tie band of 10⁻⁹. The [replay](encoding_membership.py) first reproduced all byte labels. For neural shading with reference coverage, it recovered the [four-direction counts](JointAccuracy.md) under both precisions. The [second calculation](test_encoding_membership.py) matched initial states and ordered weather, computed errors from site residuals and checked all 15,744 directions. Both calculations share the rendered fields.

The [complete counts](encoding_membership.txt) start with the four table rows. Subsequent lines list all observed patterns by prediction precision, target precision, material and coverage source. L, T and H mean lower, tied and higher under the larger penalty. Positions give thickness drift, thickness error, roughness drift, normal drift, roughness error and normal error. The qualifying pattern is LLHHHH. Unlisted patterns have count zero. No held-out storms or new fits enter this comparison.
