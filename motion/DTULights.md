# Five of seven nominal DTU lighting patterns can be reconstructed

Holding out an image does not always withhold a new lighting constraint. In the [DTU multiview study](https://roboimagedata.compute.dtu.dk/?page_id=36), the nominal all-on lighting pattern is the sum of two disjoint patterns. For a static scene viewed by one fixed camera, a linear combination of the remaining six responses predicts **five of the seven** patterns in turn. The other two can reveal information missing from the remaining patterns, even though every lamp has appeared.

This is a calculation on the published switches. We did not test the photographs. It assumes additive, stable contributions in a common linear channel after removing any constant offset. Even light reflected between objects can be included if its contribution obeys superposition. Clipping, exposure changes or an uncorrected background can break the identities. An [unknown shared background](DTUOffset.md) makes the all-on reading ambiguous.

## Which patterns add information?

We read [Aanæs et al., Figure 4 and §3.5](https://backend.orbit.dtu.dk/ws/files/143897869/hkkr_Large_scale_data_for_multiple_view_stereopsis.pdf) twice at different scales and checked the 112 dot colours. Each diagram has five horizontal bands with 2, 4, 4, 4 and 2 lamps from top to bottom. A 1 denotes an active band. Numbers below refer to the figure, without assuming an order for image files.

| Held out | Bands | Rank of other six | Previously unseen active lamps | Certificate |
|---:|---|---:|---:|---|
| 1 | 11000 | 5 | 0 | P4 − P6 |
| 2 | 11100 | 5 | 0 | P4 − P7 |
| 3 | 11110 | 4 | 0 | Bands 4 and 5 |
| 4 | 11111 | 5 | 0 | P1 + P6 |
| 5 | 01111 | 4 | 0 | Bands 2 and 1 |
| 6 | 00111 | 5 | 0 | P4 − P1 |
| 7 | 00011 | 5 | 0 | P4 − P2 |

P denotes the response to a lighting pattern. The full switch matrix has rank five. For pattern 3, suppose a point responds by one unit to just one lamp in band 4. Alternatively, let it respond by one unit to just one lamp in band 5. The six retained observations agree exactly, while the withheld response changes from one to zero. For pattern 5 use bands 2 and 1 in that order. Both constructions allow nonnegative responses. They exhibit ambiguity in unrestricted linear transport. They do not assert that a specified surface model realizes either example.

## How to use this result

A reconstruction test on patterns 1, 2, 4, 6 or 7 can still detect calibration problems, noise or failure to model appearance. Include the displayed linear predictor as a control when the assumptions hold. Report the two other folds separately when testing whether the model predicts a new lighting constraint. No fold introduces a lamp absent from all training patterns. Whether any point receives that light or has a measurable response is a separate matter.

For a fixed-geometry study use the structured-light reference points described on the [release page](https://roboimagedata.compute.dtu.dk/?page_id=36). A surface reconstructed from the multiview photographs may reuse the withheld image. Check local scan support and visibility at each position. [Sections 3.2–3.5 of the study](https://backend.orbit.dtu.dk/ws/files/143897869/hkkr_Large_scale_data_for_multiple_view_stereopsis.pdf) describe incomplete scans and occasional shading by the robot. The nominal rank gives no guarantee of usable photometric rank at a site. A static scan cannot establish a weather response or independently identify microscopic normals and roughness.

Run `python -B motion/test_dtu_lights.py`. The [plan](DTUPlan.md) applies the [lighting span test](LightSplit.md) before inspecting captured responses. The [calculation](dtu_lights.py) uses rational elimination. The [second check](test_dtu_lights.py) uses determinants of minors, tests each response certificate and checks the table.
