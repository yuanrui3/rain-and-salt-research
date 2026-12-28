# Two observations missed a change in the footprint

[Plan](BoundaryPlan.md) · [All times](foot-boundary.txt) · [Replay](foot_boundary.py) · [Integer and scalar checks](test_foot_boundary.py)

At 10 seconds the two orders of a wash and a stamp left film at exactly the same places. At 14 seconds both footprints were clear. The [original observations](README.md) missed a two-second interval when **17 locations had film in only one order**.

![Shared film in the two orders at 11 and 12 seconds](foot-boundary.svg)

| Seconds | Film in both | Wash first only | Stamp first only | Neither | Locations with different thickness in both films | Fraction of total absolute thickness difference outside shared film |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | 110 | 0 | 0 | 111 | 41 | 0.00% |
| 11 | 110 | 0 | 0 | 111 | 41 | 0.00% |
| 12 | 56 | 17 | 0 | 148 | 24 | 41.46% |
| 13 | 56 | 17 | 0 | 148 | 24 | 34.69% |
| 13.5 | 56 | 17 | 0 | 148 | 24 | 30.69% |
| 14 | 0 | 0 | 0 | 221 | 0 | unavailable |
| 16 | 0 | 0 | 0 | 221 | 0 | unavailable |

The affected locations start bare, inside the stamp and on the washed side. At 8 seconds they have 0.25 mm if the wash follows the stamp and 0.5 mm if it comes first. Removal at 1/16 mm per second exhausts the smaller dose at 12 seconds. The larger dose survives until the imposed clearing at 14. At 12 seconds each of the 41 changed sites contributes 0.25 mm of absolute difference. A comparison restricted to film in both orders drops 17 of those contributions.

All 112 replays agreed with the integer formula. Controls without the stamp agreed across orders. This synthetic example separates a physical quantity in the model from the set where a material comparison is defined. The fraction in the last column concerns thickness alone. [What happens to the mean roughness contrast?](BoundaryCohort.md)
