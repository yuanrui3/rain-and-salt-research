# Which questions can the drying rock answer?

**Columbia’s STAF release documents one view of the rock under six lights.** That makes it a candidate for testing whether a method can predict a missing light during a single drying run. It cannot test a camera orbit or tell us how the same surface would respond to a different weather history. This is a documentation review. No sample files were opened and no image performance was measured.

The [geometric audit](Geometry.md) now tests all six lamp exclusions using the specification. It yields a conditional bound on directional span. No sample image entered that calculation.

A [synthetic noise check](Sensitivity.md) shows how a held-out light can miss a poorly constrained normal component even with full rank.

A separate [site uncertainty protocol](SitePlan.md) tests whether the incident rays can lie on a conic as the surface position varies. This matters for [two observations under unknown gains](TwoVisits.md). It also checks four-lamp layouts for [three independent visits](ThreeVisits.md). These are conditional geometry tests. They do not determine the unknown camera calibration. The [aggregate geometry check](SiteResults.md) found opposite determinant signs inside the proposed domain. It leaves the real site's status open.

## Calibration directory

The [dome specification](https://www.cs.columbia.edu/CAVE/databases/staf/STAF_doc.html) lists multiple calibrations. Its ZIP directory contains 641 entries. We found 13 camera 7 file paths under 12 distinct calibration labels, including both a direct and a nested path under one label. No path contains the rock identifier tvBTF20. These counts cannot establish how many calibrations differ numerically or which applies to the rock. Resolve the mapping from independent documentation before estimating directions. Never choose a calibration by minimizing withheld image error.

Run `python staf/directory.py` for the synthetic check. For the optional research check use the Dome Specification archive under [Columbia’s terms](https://www.cs.columbia.edu/CAVE/databases/staf/download.php) with `python staf/directory.py --source < README.zip`. The [checker](directory.py) verifies the original digest and reads filenames without opening or extracting any member.

## Calibration guide

The plain-text guide inside the [dome specification](https://www.cs.columbia.edu/CAVE/databases/staf/STAF_doc.html) describes the acquisition layout. We found no explicit association of the rock with a calibration. Section II warns that some lamps have inconsistent reference normalization because the sample and reference boards differ in size. We have not established which of the released lights are affected. The [geometric test](Plan.md) avoids selecting a camera and cannot validate the normalization.

## How to verify the design

1. Find the drying rock in Columbia’s [sample catalogue](https://www.cs.columbia.edu/CAVE/databases/staf/download.php). Its identifier is `tvBTF20`, with a 360 × 360 grid at 11 times. [Gu et al., Figure 2](https://www.cs.columbia.edu/CAVE/publications/pdfs/Gu_TOG06.pdf#page=3) give a mean spacing of two minutes. Use recorded times for any temporal analysis. The mean cannot establish uniform spacing.
2. Compare the [database overview](https://www.cs.columbia.edu/CAVE/databases/staf/STAF_about.html) with the [dome documentation](https://www.cs.columbia.edu/CAVE/databases/staf/STAF_doc.html). The larger acquisition used 16 views and 80 useful lights. The released subset uses camera 7 and lights 53, 54, 80, 83, 106 and 107. We expect 66 measurement images across 11 times. The file count remains unverified. The device identifiers alone give no angles. Multiple calibration periods are documented.
3. Read the [file descriptions and exceptions](https://www.cs.columbia.edu/CAVE/databases/staf/STAF_format.html) alongside [Gu et al., §§4.1–4.2](https://www.cs.columbia.edu/CAVE/publications/pdfs/Gu_TOG06.pdf#page=4). Distinguish the following evidence before choosing any inputs.

| Record | Interpretation | Consequence |
|---|---|---|
| Measurement images | The authors describe a common sampling grid and normalization using a white standard. Filenames identify light, view and time. | Verify the actual units and processing before comparing model outputs. A normalized measurement need not equal scene luminance. |
| Sample coordinates and timing | The format describes spatial correspondences, exposure information and interval timestamps. | A coordinate file for another camera does not provide an image from that camera. A timestamp for a sweep gives no per-light proof of stationarity. |
| Reflectance fits | The published procedure estimates specular strength and roughness using all directions and views. | The supplied fits risk exposing a withheld direction. Exclude them from inputs, targets, masks and model selection. The fitted roughness is model dependent. |
| Temporal fits | Columbia explicitly lists `tvBTF20` among the samples lacking a STAF factorization for specular strength and roughness. | This exception concerns the temporal fit. It neither implies a missing measurement nor establishes constant roughness. |

The paper reports 22 seconds for a full capture. The interval between the six released lighting conditions remains unspecified. Changes during that interval could look like a lighting effect. Matching the correct calibration period and bounding within-sweep drift are prerequisites for interpreting the comparison physically.

## Proposed diagnostic if those checks pass

Verify the camera, all six light identifiers and the time index for every sweep, then match calibration and point coordinates. Freeze the processing, sample support and comparison rules independently of the withheld measurements. Require valid registration, known encoding, controls for clipping and an independent bound on change during a sweep. Without these, report the missing checks and withhold a physical interpretation.

- Leave out one complete light direction across all 11 times. Repeat for each of the six directions with independent fits and no tuning across folds. Use the same five other directions at each time for all candidates. Exclude the supplied reflectance fits and anything derived from them.
- Compare a fixed physical model and a learned material against the mean of the five observed responses at the same site and time. Match the forward calculation to the recorded normalization. Keep any spatial and temporal selection independent of the excluded direction.
- Report absolute response error and absolute error in the signed change between consecutive times. Average channels and sites first, then times or adjacent intervals, then directions equally. Use common valid sites for differences. Report missing support, failures and every direction separately. The six folds share one drying run.

This would measure prediction under another light **using other observations from the same sweep**. Forecasting across a time skip would require a separate temporal holdout. Attributing a difference to a player action or weather order requires paired histories. Validating normals and roughness requires independent channel evidence and [verified lighting sensitivity](../relighting/Plan.md). The reviewed documentation supplies none of these comparisons. No STAF images, fitted arrays or software are included here.
