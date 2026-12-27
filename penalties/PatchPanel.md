# Wide light coverage can miss the most sensitive specular measurements

The most spread-out light ring in a [synthetic frost example](PatchLight.md) gave the **weakest** local measurement of the two surface slopes and roughness together. Under equal additive noise, eight lights just 5° from the viewing axis gave the strongest minimum response. The geometric score alone favored 60°. Both the frozen neural material and the analytic material gave the same ordering.

The [diffuse coverage bound](../staf/Directional.md) uses directions because they are the rows of the linear observation operator. For a nonlinear highlight, the relevant rows near a fixed material are derivatives of the measured intensity. A well-spread ring can sit far from the highlight.

## Measurements

Each ring has eight evenly spaced azimuths. For each site, form an eight by three matrix with a row per lamp. Its smallest singular value divided by √8 gives the weakest RMS response over unit perturbations. In the geometry column each row is an incident direction. In the other columns each row is the derivative of linear specular intensity with respect to two tangent slopes and roughness. These scores have different units. Compare the ordering of rings within a column.

| Polar angle | Geometry | Neural median | Analytic median |
|---|---:|---:|---:|
| 5° | 0.06163 | 3.842 | 3.831 |
| 15° | 0.18301 | 0.08068 | 0.08053 |
| 30° | 0.35355 | 0.002848 | 0.002845 |
| 60° | 0.50000 | 0.00009627 | 0.00009618 |

Each material contributes 192 cases from three frost codes, four phases and sixteen sites, with repetitions. All 192 favored 5° under both the native and quarter-size roughness perturbations, with no ties to 10⁻⁹. No score was at or below 10⁻⁹. With native units, the smallest neural ratio of the 60° score to the best score was 0.00001670 at code 33, phase 0, site 14. The [output](patch-panel-checked.txt) lists each ring’s minimum, median, maximum, count at or below threshold and unique wins, followed by ties, geometric misses and the worst ratio with its location.

## A failed check outside the scored rings

The [initial protocol](PatchPanelPlan.md) checked 19,008 partial derivatives per material including an overhead control. Centered differences of the original binary64 shader with Richardson extrapolation disagreed with complex steps beyond the specified tolerance in four entries per material. Every failure involved the overhead control. With zero-based row indices in code, phase, site order, they were

| Material | First slope | Second slope |
|---|---|---|
| Neural | 147 | 37, 101, 165 |
| Analytic | 18, 147 | 37, 101 |

We retained the steps and tolerance. The [additional check](PatchPanelCheck.md) used the equivalent distribution denominator ‖n × h‖² + r⁴(n·h)² to avoid subtracting almost equal quantities. Both that centered check and a hand derivative of the log response agreed with complex steps at all entries. This is consistent with cancellation in the original numerical evaluation. The original mismatch counts may vary by machine.

Run `python -B penalties/test_panel_audit.py`. The [audit](test_panel_audit.py) prints numerical disagreements to standard error, including the control. It checks all scored directions against the original shader and all directions against the [alternative calculations](panel_reference.py). The [panel code](patch_panel.py) differentiates the response to the material outputs, holding site and input fixed.

These are local sensitivities in an unsaturated, linear intensity channel at full coverage. Bright near-axis highlights can clip. Changing exposure, noise or material range could change the ranking. The cases share inputs and provide no estimate of performance on new surfaces.

[Clipping the highlights](PanelClip.md) tests whether the ring ordering survives a finite ceiling.
