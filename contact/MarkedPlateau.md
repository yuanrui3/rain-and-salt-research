# One code can hide a moving normal

In the [final material test](MarkedMaterial.md), a normal-only answer needed zero bits at one of 221 registered sites in phase 251. For both materials the site was 169. Every depth returned the same three bytes, (128,128,255). Yet the largest angular departure from the dry normal was **0.306° for the neural material and 0.407° for the analytic material**.

The original encoding maps [−1,1] to [0,1] before rounding. At eight bits a zero component maps to 128, exactly on the rounding boundary. The alternative signed encoding reserves a value for zero and uses codes −127 through 127. The following counts give sites with only one code triple across 256 depth levels. Both materials gave these same counts. The counts alone do not identify whether the same sites remain constant.

| Phase | Eight-bit offset | Eight-bit signed | Either convention at 10, 12 or 16 bits |
|---|---:|---:|---:|
| 142 | 0 | 1 | 0 |
| 251 | 1 | 1 | 0 |

Higher precision removed the constant triples in these tests. Even at 16 bits some sites did not distinguish every depth. The [scores](marked-plateau.txt) retain the minimum and maximum number of distinct labels for every setting.

The [calculation](marked_plateau.py) checks every code against an independent scalar evaluation. It measures angles by both the cross product with the dry normal and the chord length. The [plan](MarkedPlateauPlan.md) specifies the two rounding rules. A constant code permits a zero-bit response for that particular label query when the table and site are known. It does not establish a stationary material, a safe state reset or a visually imperceptible difference.
