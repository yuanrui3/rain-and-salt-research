# Which frame should stay still?

**Copying a shading normal in camera coordinates erased every change in brightness at the tracked points. It also produced 17.27° of drift relative to the object.** A second faulty control erased surface detail. Its drift relative to the object was zero, yet its normal was wrong by 5.55° on average. Both a reference and a common coordinate frame matter.

![Mean angular errors for four synthetic controls. The correct normal turns in camera coordinates. Removing surface detail keeps zero object drift with nonzero error against the reference.](drift.svg)

[Plan fixed before running](Plan.md) · [Vector calculation](turn.py) · [Independent scalar replay](audit.py) · [All counts and scores](results.txt) · [Figure](figure.py)

A [second experiment](ReturnResults.md) follows each point through gaps. The adjacent check missed all 278 changes on reappearance, while checking only the same pose missed a sliding pattern.

## A rotating sphere with known detail

We turned a sphere through 20 successive 18° steps, including the return to its initial orientation. At each step we compared the same object points in both views. Geometry alone determined whether a point passed the visibility and angle test. Of 4,320 anchor pairs, 1,008 passed in both views, 216 entered, 216 left and 2,880 were outside the accepted region in both views. Each pair of views contributed equally after averaging its 50 or 51 retained sites. These are repeated observations of one invented object.

Attached rotates the correct detail with the sphere. Smooth retains just the geometric normal. Sliding shifts the fine pattern in longitude. Frozen copies the first camera-space shading normal for each pair, resetting at the next pair. It diagnoses a local failure and does not represent one continuous trajectory.

Each camera-fixed lamp moves by 18° in object coordinates at every step. The table gives mean absolute change in the central lamp's signal and error in its signed change against Attached. All three lamps favored Frozen if judged only by the smallest raw change. All three showed its failure relative to the reference.

| Variant | Raw change | Change error |
|---|---:|---:|
| Attached | 0.10662 | 0 |
| Smooth | 0.10551 | 0.02176 |
| Sliding | 0.08765 | 0.05204 |
| Frozen | 0 | 0.10662 |

Run `python motion/turn.py` and `python motion/audit.py` from the repository root. The first checks front intersections, tracked membership, frame rotations and lighting. The second computes all 36 measurements by scalar longitude and latitude arithmetic, including the return to the first view. These are cosine intensities without specular highlights. We tested no camera footage, model or engine.

## What an independent multiview capture could test

The [DiLiGenT-MV release](https://sites.google.com/site/photometricstereodata/mv) documents five objects, 20 viewpoints per object and 96 lighting conditions per view. It lists meshes, normal references, masks, camera calibration and light intensities. [Cao et al., §4](https://openaccess.thecvf.com/content/CVPR2024/papers/Cao_SuperNormal_Neural_Surface_Reconstruction_via_Multi-View_Normal_Integration_CVPR_2024_paper.pdf#page=5) describe a fixed camera with the object rotating. This suggests a possible independent check of registration across static poses. The invented sphere does not reproduce that rig. We reviewed documentation only.

Before any comparison, verify camera conventions, distortion, scale, per-view light frames and channel normalization. Reserve whole views, with reference meshes used only for correspondence and visibility checks unless every method receives the same geometry. Establish object-space anchors on triangles with stable barycentric coordinates. Require common support and independent first-hit and boundary checks. Report missing predictions on eligible sites. Compare each prediction against the reference at that view and compare **changes** against the reference change. A repeated lamp index alone does not establish matched illumination on the object. A [lighting design check](LightSplit.md) separates a new photograph from a new linear constraint and examines how pose estimates and fitted maps can depend on held-out images.

Geometry-derived reference normals cannot establish the true microscopic shading normal or roughness. Viewpoints from a static object do not test temporal flicker, material evolution or causal response to weather. These need separate observations. Keep objects as the units of transfer and never treat individual lights or pixels as independent objects.
