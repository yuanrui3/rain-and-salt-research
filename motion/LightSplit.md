# When a held-out photograph adds no lighting constraint

With lamps A, B and C, measure A+B and B. The camera has never seen A alone, yet subtracting its two readings predicts A exactly in a linear system. A test under A can still reveal noise or model error. It cannot distinguish two light responses that agree exactly on both inputs.

Now measure A+B and B+C. All lamps have appeared. Responses (1,0,1) and (0,1,0) both give readings (1,1), yet A+C gives 2 and 0 respectively. Strictly positive examples follow by adding the same positive vector to both. Lamp coverage alone cannot decide what is predictable.

## A small exact census

Following the [design](LightSplitPlan.md), we chose two distinct, unordered input patterns from the seven nonempty subsets of three lamps and queried a third distinct pattern. Each lamp is off or at unit output. These are 105 invented designs at one fixed point and view.

| Query includes a previously unused lamp | Outside input span | In input span |
|---|---:|---:|
| No | 51 | 18 |
| Yes | 36 | 0 |

For the 18 exact reconstructions, the largest possible amplification of unit-bounded input errors was 2. This excludes measurement error in the query. Both addition and subtraction can attain the bound. A repeated linear constraint can be useful for precision.

**Check by counting.** A query introducing a lamp has both inputs among the three nonempty patterns on the other two lamps. There are three choices of missing lamp, three choices of input pair and four queries containing that lamp. No input pair misses two lamps. This accounts for 36 cases. A dependent triple has one row equal to the sum of two disjoint rows. To see this, if both input rows have exclusive coordinates and share a lamp, binary outputs force both coefficients into {0,1} and forbid setting both to one. For disjoint inputs only their sum is new. For nested inputs only their difference is new. Each of the three two-lamp unions splits in one way. The three-lamp union splits in three ways. Each triple gives three choices of query. This yields 18 dependent designs. The remaining 51 reuse only seen lamps while adding a constraint.

The [calculation](light_split.py) projects the query onto the two input rows using rational arithmetic. If the residual is nonzero, its positive and negative parts give two nonnegative responses. Their reading difference is zero for either input and equals the squared residual norm for the query. The [independent check](test_light_split.py) uses integer determinants, substitutes each certificate and checks all four noise corners. Run `python -B motion/test_light_split.py` from the repository root.

## Which claims can use a capture?

[Debevec et al.](https://doi.org/10.1145/344779.344855) used sampled incident lighting to relight a subject. Here we apply the standard row-span criterion to the choice of a test image. It assumes linear radiance, stable geometry, view, material and exposure, and calibrated intensities. Test each camera and channel separately. Saturated pixels, unknown gains and changing conditions require separate handling. Outside the span means ambiguity for unrestricted nonnegative responses in some cases. A particular material model or measured input can narrow the possibilities.

* **Patterned lighting.** [Ma et al.](https://svbrdf.github.io/publications/OpenSVBRDF/project.html) describe two views, 64 learned patterns, subsequent adjustment under 63 effective linear lights and a final reflectance fit. The [OpenSVBRDF maps](https://opensvbrdf.github.io/) include anisotropic roughness and normals. A fitted map may already depend on a photograph removed from a later evaluation script. Trace the entire fit and alignment, including both cameras, or exclude the map from prediction. Reserve all exposures and derived inputs of each excluded pattern. Require a documented pattern matrix for the span check. The [code repository](https://github.com/OpenSVBRDF/OpenSVBRDF_source_code#readme) describes raw access for two examples. Neither the catalogue size nor the code license establishes permission or availability for a full raw-data study.
* **Scanned geometry.** [Logothetis et al., §3](https://arxiv.org/html/2412.16737v1#S3) describe LUCES-MV. The authors distinguish ten pose-aligned objects from five unaligned objects. They align meshes with a processed average of photometric images and render reference normals and masks from the meshes. Scan geometry provides separate shape evidence. The pose can still depend on the image being scored. For an independent light test, derive alignment from separate calibration or allowed images only, or explicitly condition on the supplied registration. Exclude both cameras and all repeats of a held-out turntable pose when testing new poses. Keep whole objects together for transfer.

This was a documentation review. We measured no capture ranks and inspected no sample images. Neither source establishes a registered change in roughness during weather exposure. Compare geometry normals, fitted shading parameters and excluded-light image errors separately.

In a [separate analysis of the DTU lighting diagram](DTULights.md), five of seven nominal patterns can be reconstructed from the other six under linear superposition.
