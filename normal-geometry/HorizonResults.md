# Does changing the lighting hemisphere reverse the compression decision?

**The primary test failed. At 5 mm the bounds left the comparison unresolved.** The [protocol](HorizonPlan.md) required the upper bound on Area minus Original to be strictly below −10⁻¹². We tested the analytic stamp at eight seconds at the original block placement only.

Both streams store the same pair of normal fields in 672 bytes, including the scales. Area changes selector indices to reduce the filtered error in the signed normal difference. We leave the encoder fixed and compare each stream to the uncompressed stamp response under the same white diffuse lamp.

## Bounds over every hemisphere

Each entry measures a difference of mean squared errors or a bound on that difference. All values in the tables are multiplied by one million. Negative differences favour Area. The full-sphere value is the centre of each interval. We add and subtract the smaller radius separately at each of 165 sites before averaging. The last two numerical columns therefore use the mean of the minima.

| Width | Full sphere | Mean B₁ | Mean B₂ | Lower | Upper | Bound decision |
|---|---:|---:|---:|---:|---:|---|
| 5 mm | -0.053522465 | 1.4770581 | 0.15594748 | -0.20946234 | 0.10241741 | unresolved |
| 0 mm | 0.013367799 | 2.225319 | 0.13970575 | -0.12633795 | 0.15307355 | unresolved |

## Six fixed hemisphere axes

Each row averages over directions across one hemisphere. It does not represent an individual lamp. The 0 mm measurement uses the centre sample. A tie lies within 10⁻¹² of zero before scaling.

| Width | Axis | Area | Original | Difference | Decision |
|---|---|---:|---:|---:|---|
| 5 mm | +x | 0.71102736 | 0.76499594 | -0.053968578 | win |
| 5 mm | -x | 0.71377977 | 0.76685612 | -0.053076351 | win |
| 5 mm | +y | 0.7129194 | 0.76644916 | -0.053529759 | win |
| 5 mm | -y | 0.71188773 | 0.7654029 | -0.053515171 | win |
| 5 mm | +z | 1.4136937 | 1.5214371 | -0.10774344 | win |
| 5 mm | -z | 0.011113463 | 0.01041495 | 0.00069851319 | loss |
| 0 mm | +x | 1.1181423 | 1.1057219 | 0.012420395 | loss |
| 0 mm | -x | 1.1224575 | 1.1081423 | 0.014315202 | loss |
| 0 mm | +y | 1.1209477 | 1.1075868 | 0.013360873 | loss |
| 0 mm | -y | 1.1196522 | 1.1062774 | 0.013374724 | loss |
| 0 mm | +z | 2.222242 | 2.1967603 | 0.025481723 | loss |
| 0 mm | -z | 0.018357825 | 0.017103951 | 0.0012538743 | loss |

At 5 mm the six axes show opposite strict rankings. At 0 mm the six axes do not demonstrate a reversal. Six directions cannot establish a universal ranking on their own.

## Checks and limits

The [angular decomposition](Horizon.md) and independent spherical polygon products agreed within the [specified tolerances](HorizonPlan.md). The replay checks both decoders, the original geometry scores, nine spatial weights, opposite hemispheres and the signed vector residual. The [archive](horizon.txt) also gives the linear and absolute-value energies for the two errors and their difference and sum.

The hemispheres can point below the surface in this mathematical test. Only the clamped cosine controls whether a direction contributes. The [earlier twelve-lamp comparison](../hodge/RefineResults.md) used a different lighting law with gloss. Neither experiment measures perception or performance in a renderer.
