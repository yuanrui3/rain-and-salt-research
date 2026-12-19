# Can a stationary shading error look stable across views?

## Scope fixed before running the controls

The [DiLiGenT-MV documentation](https://sites.google.com/site/photometricstereodata/mv) motivates a static multi-view registration test. [Cao et al., §4](https://openaccess.thecvf.com/content/CVPR2024/papers/Cao_SuperNormal_Neural_Surface_Reconstruction_via_Multi-View_Normal_Integration_CVPR_2024_paper.pdf#page=5) describe a fixed camera and an object on a turntable. Our numerical control is invented. It assumes an orthographic view, a sphere and three lamps. No benchmark files, trained models, sample images or weather states enter.

## Frame convention and sites

The camera looks toward the origin from positive z. A unit sphere rotates about y by 18° between each of 20 views. Include the last-to-first pair. Use the right-handed rotation taking +z toward +x for increasing angles. Each of 216 object anchors has latitude b in {−20°, 0°, 20°} and longitude u = 2.5° + 5°j for j = 0,…,71. Its position and geometric normal are

    g = (cos b sin u, sin b, cos b cos u).

Use the orthonormal frame with east E = (cos u,0,−sin u), north N = g × E and outward g. A site is eligible when the geometric normal has camera z at least 0.6 at both views. Compute eligibility only from geometry. Count retained, entering, exiting and absent sites over all pairs. Treat each ordered pair equally after averaging sites within that pair. Do not resample anchors as independent scenes.

## Signals

Use slopes a = 0.12 sin(5u + b), c = 0.08 cos(3u − 2b) and unit shading normal normalize(g + a E + c N). Camera-space unit lamp directions are +z and the rotations of +z by ±25° about y. Intensities are positive-part dot products. No estimation, self-shadow beyond cosine clipping or specular lobe. These are diagnostic fields only.

- Attached. Rotate the object shading normal into the camera frame.
- Smooth. Use the rotating geometric normal alone.
- Sliding. Recompute the two slopes at u plus the turn angle, with the correct rotating tangent frame.
- Frozen. For each adjacent pair, copy the first camera-space shading normal to the second view at the same anchor. Restart from the true first view for every pair. This local fault is not a global trajectory.

## Endpoints and checks

Report each variant's mean angular drift between the two camera-space normals and again after inverse rotation into object coordinates. Also report mean endpoint angular error against the true shading normal in object coordinates. For every lamp report mean absolute raw intensity change and absolute error in signed change relative to Attached. Use degrees for angles. Include the change in lamp direction after transport into object coordinates. A new view with the same lamp identifier need not preserve light direction at the site.

Check whether Frozen has less raw motion than Attached despite larger object drift and signed-change error. Check whether Smooth ties Attached within 1e-9 degrees on object drift yet has endpoint error above that tolerance. Report Sliding even if it fails to register. Use 1e-10 for intensity comparisons. Require fixed decisions across all lamps for any all-lamp claim.

Independently check rotations by direct longitude addition, visibility by front sphere intersection, object and camera dot products, and angles by a chord-based formula. Verify all adjacent counts and wraparound, tangent handedness, stable anchor identity, no accepted back-facing samples and an identity-motion control. Use absolute tolerances 1e-9 degrees and 1e-10 otherwise. Withhold interpretation on disagreement. No claim about the real object poses, temporal capture, moving-view realism or physical completion of a weather event follows from this check.
