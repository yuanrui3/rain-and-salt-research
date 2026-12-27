# Which observations need to stay together?

Two experiments use the same grid of 16 sites. One asks whether a sequence of roughness readings identifies a past shift. The other asks whether an update schedule changes the weather response more under one training loss than another. **Keeping the same number of readings does not guarantee the same answer.**

## Follow the location through time

In the [displacement experiment](../contact/ChangingLoss.md), two starting depths differ by one code. A shared shift leaves that difference unchanged, yet the difference in rounded roughness can change. The figure compares two possible past shifts on the original synthetic surface. We read six sites at the start and after each of two downward moves. Each cell compares the signed roughness differences under the two candidate shifts.

![Six columns show the same roughness comparisons over three visits. Hiding site 4 throughout leaves two distinctions. Hiding 4, then 0 twice, removes every distinction.](reading.svg)

To withstand the loss of one fixed site, two sites must distinguish a given pair of shifts. They may do so on different visits. With a changing loss, two sites must distinguish that pair **at the same visit**. The visit can depend on the pair. The [pairwise test and its precedents](ObservationContext.md) explain how this depends on the allowed loss patterns. In this example site 4 distinguishes the shifts only at the start. Site 0 distinguishes them only later.

On the four known surfaces, [eight locations](../contact/PanelTransfer.md) suffice when the missing location stays fixed. [Nine are necessary and sufficient](../contact/ChangingLoss.md) when it can change. Both results assume the phase and missing indices are known and the walk spans at least two units within 16 ticks. If we can continue the example walk instead, [two more downward moves](../contact/ContinuationLoss.md) suffice on the original surface. The moves change both depths. Moving the camera alone supplies no such guarantee.

## Follow the storm through the comparison

In the [weather experiment](../penalties/StormSites.md), form the wet-first minus dry-first response at a site under each update schedule. Subtract the early response from the late response. This calculation needs all four readings at that site. Use the same sites for both models. Keep clear observations, since a measured zero differs from an unavailable reading.

For each model square the signed change, summing components for a normal. Average within each storm pair, then across the 164 pairs. Take the square root. Compare the two training weights by subtracting drift at the lower weight from drift at the higher weight.

| What changes? | What remains matched? | Result for shading normals with continuous frost |
|---|---|---|
| [Fixed site weights](../penalties/StormSites.md) | Every pair uses the same normalized nonnegative weights. | Higher drift for every choice. |
| [Which site is absent](../penalties/StormSwitch.md) | Both models and all four readings share each pair’s five sites. | Switching one location in three pairs reverses the sign. |
| [How pairs are weighted](../penalties/PoolSites.md) | Exactly the same observations in both calculations. | On one seven-site set, the difference changes from +0.430171 to −0.020450 millionths. |

In the last row, 24 pairs kept seven sites and 140 kept six. Pooling the 1,008 site scores gives each complete pair 7/6 the weight of an incomplete pair. That changes the question from the average squared change per storm pair to the average per available reading.

The [joint search](../penalties/JointSites.md) used the **fixed** missing location along each displacement path. For the weather comparison it allowed a different omission in each storm pair. It found 102 seven-site choices on the original surface that met both criteria. The count does not cover losses changing during the path.

These are synthetic examples selected after examining the scores. The weather comparison rounds frost at the input in its eight-bit condition. The displacement experiment rounds roughness at the output. Neither supplies measured visibility, perceptual thresholds or a result on unseen storms.

Run `python -B article/test_reading.py` to check the [figure](reading.py) and its numerical sources.
