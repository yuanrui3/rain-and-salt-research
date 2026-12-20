# A steadier thickness response came with a less stable light signal

Raising the training weight on timing consistency reduced drift in the predicted thickness contrast. After lighting, **drift in the intensity contrast rose by 17.71% under the eight planar lamps and 15.65% under the four off-plane lamps**. Error against the fixed reference also rose in both groups. This reproduces the direction of the [material result](../penalties/README.md) in both prespecified groups with eight-bit frost and all sites resolved.

[Design published before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/a52924e144c95876c173eab397e88e500165f8d4/area-average/StormLighting.md) · [All methods, lamps and controls](storm.txt)

## What the two scores measure

Each synthetic storm pair contains the same two events in opposite orders. The solver can update early or late during the common weather that follows. For each schedule we subtract the dry-first intensity from the wet-first intensity. **Drift** measures how much this contrast changes when we move the update. **Error** measures how far the contrast is from the fixed ten-second reference, counting each schedule equally.

We reused the 164 previously inspected pairs with their existing out-of-fold predictions, the same frozen neural material and the same reference coverage. We applied the [12 lighting probes](Lighting.md) before subtraction. Values below are root mean squares in units of 10⁻⁶ of the synthetic light signal. The averages give equal weight to each pair, each of 16 sites and each lamp within a group.

| Timing model | Planar drift | Off-plane drift | Planar error | Off-plane error |
|---|---:|---:|---:|---:|
| Lower weight | 710.38 | 668.85 | 985.09 | 907.14 |
| Higher weight | 836.21 | 773.53 | 1011.27 | 937.43 |
| Scaled control | 733.19 | 687.56 | 984.79 | 910.94 |
| Uncorrected solver | 0.00 | 0.00 | 743.86 | 695.06 |

The higher weight also had more drift and error than the scaled control. The uncorrected solver had zero drift after rounding and the smallest error of the four. Its nonzero errors show that changing nothing between schedules can still leave a prediction wrong. Lamps 1 and 11 individually showed **less** drift at the higher weight. The other ten showed more. The [simultaneous lighting test](JointResults.md) checked whether combining signals first could reverse the agreement among those ten lamps within either group.

## What changed when we averaged the sites?

Averaging the 16 intensities within each lamp and history before scoring retained the increase. For each lamp and pair, mean squared drift equals squared mean drift plus the variance of drift over sites. The squared mean accounted for **93.79% and 93.72%** of the increase in mean squared drift in the planar and off-plane groups. Most of the extra sensitivity remained after averaging.

There is a separate decomposition for accuracy. The mean squared contrast error over schedules equals the squared error of their average plus one quarter of the squared drift. The timing term accounted for **93.11% and 67.56%** of the increases in mean squared error. These shares concern changes in squared scores. The table reports their square roots.

## What depended on the frost precision?

Without rounding predicted frost, resolved drift rose by **4.03% and 5.00%**. We kept the original reference for both precisions. This check isolates the change at one input to the material and gives no independent calibration of either format.

After excluding [pair 30](../penalties/Concentration.md) from scoring alone, continuous drift still rose at resolved sites, by 0.25% and 0.59%. Under the earlier material measurements that omission reversed both continuous increases. For the light signal we found a reversal only after also averaging the sites, and only under the planar lamps. That change was −7.03 × 10⁻⁸ RMS. The off-plane change was +1.59 × 10⁻⁶. The packed group directions survived this omission. The error against the fixed reference increased for the higher weight in every group, precision, spatial setting and scoring subset.

## Reproduction and limits

From the repository root run `python -B area-average/test_storm.py`, then `python -B area-average/storm.py` and compare its output with [storm.txt](storm.txt). The latter replays the earlier timing and frost precision checks before computing any light scores. In the records, main and both are the lower and higher weights. Changes compare both minus the indicated comparator. The mean error column is the RMS error of the mean of the two schedule contrasts.

Run `python -B area-average/verify_storm.py` and `python -B area-average/test_storm_report.py` to recompute group scores from lamp rows and test altered records. Independent subtraction orders and reductions agreed within 10⁻¹². Squared identities agreed within 10⁻¹⁴. No light or half-vector dot product reached zero or became negative.

The comparison measures a synthetic response to known weather and shared reference coverage. Lamps observe the same simulated sites. These results do not establish visibility, accuracy on unseen storms or performance on camera footage.
