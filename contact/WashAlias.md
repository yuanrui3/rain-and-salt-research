# Perfect dry agreement can hide the wrong stamp response

Two intervals each halve one site's film. The second changes a different site. Their [composition](LocalCompose.md) cannot fit a one-exception record. We deliberately discarded the second interval to test whether an endpoint observation would expose the loss. This shortcut is a negative control. The checked codec rejects the combined record.

All four sites agreed exactly when initially dry and unstamped. At the second site, however, the shortcut returned x instead of floor(x/2). It disagreed at **255 of 256** possible byte inputs. At the other three sites it always agreed. These counts describe the transfer function over possible inputs, not a distribution of real film depths.

## Replay a changed input

Add eight units (0.5 mm) at the second site before the two intervals. From dry, the exact output is four units and the shortcut returns eight. The difference in the stamp effect is four units for every tested start. The table reports the resulting errors in stamped minus unstamped material output across initial levels 0–8. We subtract exact from shortcut and take Euclidean length only for the normal vector.

| Material | Normal contrast error range | Signed roughness contrast error range |
|---|---:|---:|
| Neural | 0.006419–0.016559 | +0.140155 to +0.147214 |
| Analytic | 0.005877–0.016294 | +0.140499 to +0.148256 |
| Linear control | 0 | +0.105000 |

The linear control's constant normal cannot reveal this depth error. Its roughness slope of 0.42 gives 0.42 × 4/16 = 0.105. The depth-conditioned models change both channels at every eligible level. We checked their components against independent evaluators within 1e−12. These numerical differences do not establish perceptual visibility.

The [protocol](WashAliasPlan.md), [scorer](wash_alias.py) and [full output](wash-alias.txt) include the endpoint errors separately. The stamp is applied before the skip, so this is a test of reusing a history for a different input. Continuing forward from an already observed dry endpoint asks a different question.
