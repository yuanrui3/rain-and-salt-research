# The same 56 sites answer two different questions

[Design](ReaderActionPlan.md) · [All times](reader-action.txt) · [Replay](reader_action.py) · [Geometry plan](ReaderSpherePlan.md) · [Calculation](reader_sphere.py) · [Geometry results](reader-sphere.txt) · [Scalar checks](test_reader_action.py)

At 12 seconds the two synthetic stamp experiments refer to exactly the same 56 locations. One comparison keeps all 56 in a shared-film score. The other excludes all 56.

* **Change the order.** In the [wash and stamp replay](../footprint/Boundary.md), film survives on 73 sites when the wash comes first and on 56 when it comes second. Both orders have film on the same 56. Of those, 24 differ in thickness. Another 17 differ outside the shared set.
* **Remove the stamp.** In the [omission replay](../contact/README.md), both branches receive the wash at seven seconds. Without the earlier stamp, all 56 remaining sites are clear by the 12-second observation. There are no shared-film observations.

The 56 are the sites inside the ellipse where either x is positive or y is nonnegative. At ten seconds the order comparison has 110 shared sites and omitting the stamp changes 73 of those. The sets coincide at 12 and 13 seconds. Both are empty at 14 and 16.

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
