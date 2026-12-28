# The same 56 sites answer two different questions

[Design](ReaderActionPlan.md) · [All times](reader-action.txt) · [Replay](reader_action.py) · [Geometry plan](ReaderSpherePlan.md) · [Calculation](reader_sphere.py) · [Geometry results](reader-sphere.txt) · [Scalar checks](test_reader_action.py)

At **12 seconds** the same 56 sites satisfy two different descriptions. They carry film under both orders, and removing the early stamp changes their depth. None stays wet when the early stamp is omitted. The [omission study](../contact/CohortResults.md) also reports 56 jointly wet sites at **10 seconds**. Only 19 belong to both groups.

| Comparison | Time | Wet in both branches | Different depths on the full grid | Different depths among sites wet in both |
|---|---:|---:|---:|---:|
| Reverse the event order | 10 s | 110 | 41 | 41 |
| Omit the early stamp | 10 s | 56 | 73 | 19 |
| Reverse the event order | 12 s | 56 | 41 | 24 |
| Omit the early stamp | 12 s | 0 | 56 | 0 |

In the [omission comparison](../contact/README.md) the wash stays at seven seconds. In the order comparison it moves from seven seconds to three. The [stamp geometry](../contact/Plan.md) explains the overlap. Without stamping, at ten seconds the only wet sites are the eight columns with x > 0 in the seven rows with y ≥ 0. At twelve seconds, film survives under both orders inside the ellipse wherever x > 0 **or** y ≥ 0. Within the earlier rectangle, the ellipse contributes 6 + 5 + 5 + 3 = 19 sites. Each group has 37 sites missing from the other.

This distinction matters for the [order comparison](../footprint/Boundary.md). At twelve seconds, washing first leaves an extra 0.25 mm at 24 of the 56 jointly wet sites. Another 17 sites carry film only when washed first. The mean over those 56 is **3/28 mm**. Reusing the ten-second omission rectangle would give zero because the wash never touched those columns. The actual twelve-second omission comparison has no jointly wet sites, so its conditional mean is unavailable.

The [reading check](reader_sites.py) compares the archived counts with the grid geometry. It distinguishes branch order, time and units, the selection rule and the coordinates. This is a deliberate example of a wrong selection. The original readers used their intended sites. [Scope of the check](ReaderSitePlan.md).

## How much of the response does the shared-film score leave out?

Each of the 17 sites covered in just one order contributes to the full comparison. At 12 seconds these sites account for **45.66% of the summed normal distances**. The fraction for film itself is 41.46%. The sites carry different weights in each measurement.

| Time | Film thickness | Roughness | Normal distance |
|---|---:|---:|---:|
| 10 s | 0% | 0% | 0% |
| 12 s | 41.46% | 40.23% | 45.66% |
| 13 s | 34.69% | 33.76% | 37.88% |

Each percentage compares sums of pointwise magnitudes between orders. For example, multiply the [all-site mean normal distance](reader-action.txt) at 12 seconds by 221 and the [shared-film mean](../footprint/foot-boundary.txt) by 56. Subtract the second sum from the first and divide by the first. The 148 sites dry in both orders contribute zero. Summing signed vector components first could cancel changes at different sites.

At 13 seconds the 17 sites contribute 3/16 mm each, while the 24 changed sites with film under both orders still contribute 4/16 mm each. The excluded share for thickness falls to 51/147. Coverage alone cannot tell us the corresponding shares for a fitted material. These percentages describe synthetic material outputs, without any measurement of camera visibility.

[Reading plan](ReaderOutsidePlan.md) · [Rounding bounds](reader-outside.txt) · [Arithmetic](reader_outside.py) · [Direct site check](test_reader_outside.py)

## What adds across the comparisons?

Let A denote wash then stamp, B stamp then wash, and C and D their respective omissions. The two unstamped histories give identical values at the tested times. Consequently A − C equals (A − B) + (B − D) at each site. This holds for film and the signed material outputs. Taking a magnitude before adding can change the result.

| At 12 seconds, mean across 221 sites | Direct | Order | Omission | Order plus omission minus direct |
| --- | ---: | ---: | ---: | ---: |
| Film in mm | 0.11764706 | 0.04638009 | 0.07126697 | 0 |
| Roughness | 0.04848849 | 0.01899291 | 0.02949558 | 0 |
| Normal distance | 0.00692123 | 0.00280756 | 0.00411381 | 0.00000015 |

The gap was positive above 10⁻¹² for normal distances at all 24 sites with both effects. For film and roughness it was zero to tolerance. The last column uses unrounded values.

For unit normals, the three vectors end on a sphere. Fix the two step lengths u and v. The direct distance is largest when the outer normals lie on opposite sides of the middle normal along one great circle. Their components along the middle normal are fixed and opposite transverse directions minimize their dot product. Using the sine addition formula for half the two central angles gives the largest direct chord

**wₘₐₓ = u √(1 − v²/4) + v √(1 − u²/4).**

The minimum gap is u + v − wₘₐₓ. At 12 seconds the sum of these minima accounts for **52.74%** of the summed gap. The rest depends on the directions of the two steps. At 10 and 13 seconds the corresponding shares were 41.63% and 52.63%. The ratio is undefined after clearing. Renormalizing the vectors changed no gap by more than 10⁻¹². The magnitudes are small, and this calculation makes no visibility claim.

**Numerical limit.** Near an antipodal step the rounded chord can equal two even when the endpoints are slightly closer. In a [separate circle check](ReaderChordGuardPlan.md) at t = 2²⁸ the formula lost about 1.49 × 10⁻⁸ in absolute distance. When the unit vectors are available, each square root can instead be computed as half the length of the corresponding vector sum. This follows by adding the squared lengths of the sum and difference. The [alternative evaluation](reader_chord_guard.py) stayed within 10⁻¹² on the tested family and left the reported film comparison unchanged.

## What the separate solver pilot can establish

The [isolated numerical pilot](../contact/PilotResults.md) recorded 103 one-tick interruptions before final unloading. Sustained clearance began at tick 1507. The contact record left one queue at tick 2700 while the prescribed indentation remained. No image was rendered. The pilot used a different simulation and clock, and the public suite does not reproduce its private measurements. Neither replay establishes how long a mark remains visible in a production game.
