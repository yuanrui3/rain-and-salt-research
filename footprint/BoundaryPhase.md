# Changing the detail seed preserved the roughness reversal

[Design](BoundaryPhasePlan.md) · [All seeds](foot-boundary-phase.txt) · [Calculation](foot_boundary_phase.py) · [Independent check](test_foot_boundary_phase.py)

The [original example](BoundaryCohort.md) used phase 100. For the other 200 integer seeds from 0 through 200, mean absolute roughness contrast always rose between 11 and 12 seconds while the mean on the same 56 sites always fell. The stronger claim that no retained site increased held for 154 of the 200 alternatives.

| Channel | Observed change | Same-site change | Observed up, same-site down | Observed down, same-site up | Observed up, same-site down with no individual increase |
| --- | --- | --- | ---: | ---: | ---: |
| Roughness | +0.00403550 to +0.00734674 | −0.00155141 to −0.00084201 | 200 | 0 | 154 |
| Normal distance | +0.00027239 to +0.00133125 | −0.00035832 to +0.00027768 | 117 | 0 | 0 |

For normals, the original example showed no reversal. Changing detail alone produced one in 117 alternatives. Every seed here uses the same film, event sequence and trained material. The counts describe variation within this single constructed example. They cannot establish a frequency across environments. [Does the reversal survive lighting?](LampCohort.md) [Rounding the roughness output](BoundaryBits.md) affects the mean and individual decisions differently.
