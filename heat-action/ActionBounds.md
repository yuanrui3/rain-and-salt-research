# Two opposite action rankings fit the published normal summaries

For the [synthetic defrost study](../texture/InteractionResults.md), the normal error at individual endpoints rose on average with the compact encoding. The interaction error fell on average. The planned reversal rule still **failed** because only five of eight tiles met both conditions.

Can these summaries tell us which encoding predicted the response to defrost more accurately, averaged over the two weather orders? **No.** We construct two sets of unit normals that reproduce the reported endpoint, interaction and cross-term statistics, but reverse the response ranking on every tile.

This is a retrospective identification check. We use the [printed statistics](../texture/replay.txt) for the full and offset encodings on eight tiles at two replay steps, giving 32 rows. We do not use the original normal vectors. Neither construction is an estimate of the missing score.

## Three quantities

At a fixed location, let the four errors be predicted minus reference normals. For each of the two weather orders, subtract the parked error from the error after idling with defrost. Call the resulting vectors d₁ and d₂.

* E is the average of the four squared endpoint error lengths.
* A is the average of ‖d₁‖² and ‖d₂‖².
* I is ‖d₁−d₂‖².

All three may then be averaged with common nonnegative weights summing to one. The published cross term C = I−4E adds no independent constraint. The inequalities I/4 ≤ A ≤ 4E follow from the squared triangle inequality at each subtraction. The lower bound can also be seen from A = I/4 + ‖(d₁+d₂)/2‖² before averaging. The interaction discards any error shared across orders.

## A stricter example with a common target

For this construction only, give all four endpoints the same reference normal n = (0,0,1). Predictions can depend on four distinct inputs. Let m be the midpoint of the two predicted vectors for a given order. The squared distance of these two unit vectors is 4(1−‖m‖²). The average of m·n across orders and locations is 1−E/2. The average squared midpoint length is at least the square of this average projection. Hence

    I/4 ≤ A ≤ E(4−E).

The upper bound is specific to the common reference assumption. It does not replace 4E when interpreting different targets in the original study.

Every A in this interval is attainable. In a horizontal plane at z = 1−E/2, use two displacement vectors

    d₁ = (√(A−I/4),  √(I/4), 0)
    d₂ = (√(A−I/4), −√(I/4), 0).

For each displacement choose a horizontal midpoint offset perpendicular to it, of length √(E(4−E)−A)/2. Add that offset to (0,0,z), then add and subtract half the displacement. Both predictions have norm one. Each has squared error E against n. If A is zero, the displacement vanishes and any horizontal offset direction works. This also proves attainability for averages by repeating the construction.

## What the published numbers allow

The intersection of the 32 constructed intervals, in millionths of squared vector length, runs from approximately **0.94214345 to 6.99863464**. The lower end comes from I for the full encoding on tile 72816 at ten seconds. The upper end comes from E for the full encoding on tile 72814 at ten seconds. The [test](test_action_bounds.py) uses decimal arithmetic on the printed values before constructing vectors.

| Constructed example | Full A × 10⁶ | Offset A × 10⁶ | Smaller response error |
| --- | ---: | ---: | --- |
| First | 2 | 4 | Full |
| Second | 4 | 2 | Offset |

In both examples all four outputs are in the upper hemisphere. Direct vector subtraction and six pair products recover each row’s E, I and C to absolute error below 10⁻¹⁸. We have not reconstructed the actual reference surface, repeated input identities, spatial dependencies or serialized encodings. Any of these may supply extra information. The ambiguity concerns the summaries alone. To settle the original ranking the [follow-up protocol](../texture/ResponsePlan.md) specifies how to measure A on the paired predictions, retaining the actual targets and site correspondence.

The [two-endpoint calculation](EndpointGeometry.md) answers a complementary question when target directions and both individual error lengths have been retained.
