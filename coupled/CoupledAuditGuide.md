# When the surface looks right but the action looks wrong

Does a driver see the right difference between idling with the defroster and staying parked? A material can reproduce its input accurately even when the forecast supplies too much frost. We checked the prediction of that difference separately from the accuracy of the two pictures.

The experiment uses a simulated windshield to drive a synthetic ice material. Each of 128 nights per split supplies two orders of weather. After each history the driver either parks or idles for three minutes. For each registered point we subtract parked roughness from idle roughness, compare that signed difference with the reference and then average absolute errors. We keep both weather orders and both decisions on the same surface.

## What the original experiment supports

| Nights | Streaming minus coarse action error | 95% paired interval |
|---|---:|---:|
| Ordinary | −0.0084497 | [−0.0185411, +0.0015632] |
| Longer | +0.0072040 | [−0.0029681, +0.0173783] |

Both forecasts drive the same neural material. Negative favors streaming. **Both intervals include zero.** The [original comparison](README.md) failed its joint criterion. The [scoring audit](CoupledAudit.md) reproduced the means and intervals. All checks below reuse these nights. They test which choices could change a sample mean. They add no independent weather observations.

## What can explain the longer-night result?

* **Surface choice.** Even picking the most favorable of the four surfaces for streaming on each longer night leaves a positive gap. The [assignment bounds](CoupledAuditSurface.md) keep both forecasts and their target together.
* **Shader approximation.** Using the analytic shader for both predictions still gives a positive gap. A [bound on the effect of changing shaders](CoupledAuditTransfer.md) holds even with adverse changes as large as the observed differences between these two shaders.
* **Failure to clear.** [Correcting every confirmed release](CoupledAuditClear.md) reduced the gap to +0.004706. It increased the error on 47 of the 84 affected nights. The parked prediction stayed unchanged, so removing an idle error could remove cancellation between the two errors.

The pane exports omit the state needed to replay the final three minutes from an identical physical starting point. We cannot assign the remaining error to the earlier weather history or the defroster update alone.

## Where the ordinary-night result is fragile

Changing [only the reference replay](CoupledAuditSwitch.md) leaves the original ranking intact. Changing surfaces alone also preserves it under the original two-second target. Changing both can reverse it. With 32 nights per surface, [24 selected switches](CoupledAuditJoint.md) from two-second to ten-second targets suffice to reverse both shader comparisons. Fewer cannot do so.

Deliberate selection and random shuffling answer different questions. With the ten-second reference on every ordinary night, [two selected assignments](CoupledAuditCommon.md) reverse both rankings. [None of 32,768 balanced shuffles](CoupledAuditUniform.md) did. For these inputs a neural reversal [implies an analytic reversal](CoupledAuditFree.md) even without balanced counts. This compares two error gaps and gives no absolute ranking of the shaders.

## Implication for evaluation

Report parked and idle errors alongside their signed contrast. Test the release mask separately. Preserve night, action, surface and point identities across methods. State the numerical reference and how surfaces were assigned. The [pond experiment](../transition/README.md) uses a different physical state and has no defroster. These windshield diagnostics cannot validate a pond transition or real-world appearance.
