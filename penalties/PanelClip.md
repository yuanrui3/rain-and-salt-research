# Exposure can reverse the best lighting choice

The [linear response test](PatchPanel.md) favored the 5° ring for every site. A hard ceiling changed that result. At exposure 4, the 15° ring took the lead in 34 of 192 cases for each material. At exposures 16 and 64, every reading on the 5° ring saturated and the 15° ring won throughout.

We kept the original directions, material outputs and perturbation units. Only the readout changed to min(1, g S) for exposure g and specular signal S. Below the ceiling a derivative scales by g. Above it the reading cannot respond to a small change. We kept the eight original slots in the RMS denominator, including the zero rows. We assumed equal additive noise after clipping.

| Exposure | Clipped 5° readings, neural | Clipped 5° readings, analytic | Cases with fewer than three usable 5° readings | 5° wins | 15° wins |
|---:|---:|---:|---:|---:|---:|
| 1/16 | 0 | 0 | 0 | 192 | 0 |
| 1/4 | 0 | 0 | 0 | 192 | 0 |
| 1 | 8 | 9 | 0 | 192 | 0 |
| 4 | 712 | 711 | 31 | 158 | 34 |
| 16 | 1536 | 1536 | 192 | 0 | 192 |
| 64 | 1536 | 1536 | 192 | 0 | 192 |

Reading counts are out of 1,536 per ring per material. The last three columns give per-material totals that agree across both materials. Equal totals do not establish identical site membership. No other ring clipped. There were no boundary exclusions, tied winners or cases with all scores at or below 10⁻⁹.

At exposure 4, losing the minimum row count explains 31 of the 34 losses. In three more cases enough rows remained for a nonzero minimum sensitivity, yet a more oblique panel performed better. Counting unsaturated measurements alone misses that distinction.

The [test](test_panel_clip.py) checks independent clipping masks and compares the original eight-slot calculation to the hand derivative restricted to usable rows. After dividing by exposure, sensitivity cannot increase as more readings saturate. Removing rows only subtracts positive semidefinite terms from the Gram matrix. We checked this across the [planned settings](PanelClipPlan.md).

Run `python -B penalties/test_panel_clip.py`. The [output](panel-clip.txt) gives angle, clipped readings, cases below three usable rows, cases with score at most 10⁻⁹, median score and unique wins. These synthetic results depend on the selected frost states and simplified readout. They do not prescribe a camera exposure.

A [continuous gain search](ClipSweep.md) asks whether the six settings missed a better shared design.
