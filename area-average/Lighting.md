# Does matching the sampled area still change the ranking after lighting?

In the [material comparison](Results.md), averaging the reference alone over a 5 mm square favoured the neural material in four comparisons. Averaging each prediction over the same area favoured the fitted table every time. Those measurements directly averaged roughness and normal components, which a camera does not observe separately. Here we shade each site first and measure the effect of stamping on a scalar light signal. The purpose is to test transfer of the ranking to another observable. We have no prior preference between models.

## Fixed comparison

Publish this protocol before producing any lit scores for this contact scene. Use the [same replay, target and frozen fits](Plan.md), 17 × 13 grid and 165 interior scoring sites. Include both stamped and unstamped branches at times 2, 8, 12, 14 and 16 seconds. Use the original masks, every clear site and the omission control. Retain the original methods, even if one never wins. Include no new observations or training examples.

Use exactly the 12 directions and overhead view from the [published lighting test](../sensitivity/Transfer.md). The eight planar angles in degrees are −65, −43, −27, −8, 15, 25, 37 and 50, with azimuth zero. The four additional (polar angle, azimuth) pairs are (18, 90), (38, −90), (65, 47) and (43, 160). At each lattice node and before differencing the branches, let n be the unit normal, r the roughness, L the lamp direction and h the normalized sum of L and the view. Use

    I = max(0,n · L) [0.3 + 0.5 max(0,n · h)^(2/r² − 2)].

Require 0 < r < 1. Count strictly negative dot products for light and half vectors by material and time, including the outer ring and both branches. Keep them in the calculation. This proxy has no radiometric calibration. There is no tone mapping, exposure change, noise, shadow map or occlusion.

Interpolate each branch's **intensities** bilinearly across the grid. Take the mean over the square, subtract unstamped from stamped, then compare the resulting response to the reference response. Measure the mean squared difference over the same 165 sites. Do not take the difference of pooled squared endpoint errors. Use the same area for both predictions. Include the following width pairs in mm, listed as prediction then reference.

| Setting | Prediction | Reference |
|---|---:|---:|
| Point | 0 | 0 |
| Reference only | 0 | 5 |
| Matched | 5 | 5 |
| Prediction only | 5 | 0 |

## Decision and diagnostic

The primary unit is one time and one light group. Average the per-light squared errors with equal weights **within** each group. Use the eight planar and four off-plane lamps separately at 8 and 12 seconds. Take neural minus table throughout. Declare a neural win below −10⁻¹², a table win above 10⁻¹², and a numerical tie otherwise. This tolerance applies to the difference in mean squared signals. It is not a visibility threshold.

Count the four cases in which the reference-only setting favours the network and matched averaging favours the table. Call the earlier reversal fully reproduced only if this happens in all four. Report the reverse pattern, ties and unchanged rankings explicitly. Compare both methods with omission at all settings and retain any failure. Report each individual lamp and the range of group gaps after removing one lamp at a time from its group. Keep every lamp in the primary result. These are fixed directional probes of the same surface, with no independent replication across sites or lights.

For interpretation, separate what changed on the prediction side. Write e for a method's point response minus the averaged target response, and b for its averaged prediction minus its point prediction. The change in its squared loss from reference-only to matched is

    mean(2 e b) + mean(b²).

Report the neural minus table differences of these two terms and their sum for each primary unit. A large term does not establish a causal explanation outside the sampled fields.

## Checks and stop rules

* Reproduce the earlier four 5 mm pre-lighting matched gaps and the four reference-only gaps exactly. Retain the stamp state and time checks, before stamping, physical washout and eviction. All response errors at 2, 14 and 16 seconds must be exactly zero. The omitted response must be exactly zero even at active times.
* Check all 12 directions against a separately constructed polar and half-angle calculation at every node. Use scalar dot products and log/exp powers independently. Require absolute signal agreement within 10⁻¹², and check unit normals within 10⁻¹². Report exact-zero dot products separately if the two implementations disagree on clipping. Stop on any unexplained sign difference.
* Verify the integrated response in two ways. Average branch images with the tensor tent weights, then subtract. Separately interpolate the signed intensity difference at the four quadrant centres and average. For both compare with the difference of separately computed branch averages. Require maximum absolute error ≤10⁻¹². Test a constant signal, an affine ramp and a single nonzero centre pixel against known answers. An identity prediction must give zero error at matched support.
* Run `python -B area-average/test_signal_controls.py` to check [the lighting and averaging code](signal_controls.py) on invented surfaces before loading contact materials. These inputs include a deliberately back-facing normal to exercise clipping.
* Recompute group gaps by the factored difference of squared losses and direct per-method subtraction. Verify the two terms above against the observed gap change. Require agreement within 10⁻¹⁴ and identical decisions. Stop interpretation on failure and preserve the evidence. This test cannot establish realism in a camera or generalization across real contact materials.
