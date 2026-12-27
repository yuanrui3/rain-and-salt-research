# Six bits distinguished all 17 levels at each registered site

We asked whether the [adaptive depth queries](WashProbe.md) could use a material parameter as the readout. On the 221 fixed synthetic stamp sites, the six-bit roughness table separated all 17 possible integer film levels at each site. Five bits worked at only 55 sites for the neural material and 54 for the analytic material. Registration and an exact, site-specific table are assumed. The result does not concern extracting roughness or depth from photographs. [Location uncertainty](ProbeNoise.md) can defeat this lookup. [Adding normal slopes](ProbeJoint.md) resolves some collisions.

| Material | Smallest raw separation | Four-bit collisions | Five-bit collisions | Six-bit collisions |
|---|---:|---:|---:|---:|
| Neural | 0.017568 | 2,474 | 516 | 0 |
| Analytic | 0.017403 | 2,480 | 521 | 0 |
| Linear | 0.026250 | 2,652 | 663 | 0 |

Each collision counts one unordered pair of different levels at one site. The raw tables were strictly increasing. Their smallest separation exceeded 1/63, so no two entries at one site could occupy the same uniform six-bit bin. All higher tested widths through twelve bits also separated the levels. At five bits no linear site distinguished every level. At four bits all modes failed everywhere.

At any collision two constant response functions produce identical codes for every query. More queries cannot identify which constant was used. Conversely, at six bits we verified every inverse table and recovered all 3,550 response functions at cap 16 at the site with the smallest raw separation per mode. The narrowest six-bit separation was one code step, leaving no guarantee against even a one-code reading error.

## A rounding discrepancy shared by both numerical paths

Both evaluators produced the same rounded codes throughout. Yet the [independent rational check](test_shade_probe.py) found 221 discrepancies in the linear control at each of 4, 8 and 12 bits. Level eight produces a binary64 value just below decimal 0.3. Floating multiplication and addition reached an integer after adding one half, while the exact expression using the stored binary64 input remained slightly below that integer. Neither the number of injective sites nor the total collisions changed. The six-bit result has no such mismatch.

See the [plan](ShadeProbePlan.md), [scorer](shade_probe.py), [full results](shade-probe.txt) and [exact comparison](shade-exact.txt). This experiment uses cap 16 throughout, unlike the byte-cap bound. A lookup for one model, site and phase cannot be assumed to transfer to another.
