# Eight bits preserved both mean directions but changed individual decisions

[Plan](BoundaryBitsPlan.md) · [Counts](foot-boundary-bits.txt) · [Calculation](foot_boundary_bits.py) · [Independent checks](test_foot_boundary_bits.py)

We rounded the final roughness separately for each order of the wash and stamp. At eight bits, all 201 phases still had rising mean contrast over the changing set of sites and falling mean contrast over the same sites. Yet in **127 of 201** phases, rounding changed the answer to “Did contrast increase at any retained site?” At the original phase 100 the count rose from zero to two.

| Bits | Mean reversal | New indication of an increase | Lost indication of an increase | Sites increasing at phase 100 |
| --- | ---: | ---: | ---: | ---: |
| 4 | 182 | 133 | 9 | 4 |
| 5 | 26 | 155 | 0 | 6 |
| 6 | 181 | 148 | 3 | 4 |
| 7 | 201 | 138 | 1 | 2 |
| 8 | 201 | 113 | 14 | 2 |
| 10 | 201 | 41 | 21 | 0 |
| 12 | 201 | 10 | 27 | 0 |
| 16 | 201 | 0 | 3 | 0 |

The first three count columns describe phases. New and lost indications compare existence of an increase against the [unrounded score](BoundaryPhase.md), with its 10⁻¹² tie threshold. Even at 16 bits three phases lost every indication of an increase. The observed mean was positive throughout 5–16 bits, the retained change negative throughout 7–16 bits. At five bits the retained mean rose for 147 phases and tied for 28. [Threshold placement](BoundaryOffset.md) helps explain that dip. [Can the rounded codes certify the original signs?](BoundaryBounds.md)

## A sufficient bound

Let L = 2ᵇ − 1. Each component is rounded to the nearest code after scaling by L. The absolute contrast error is at most 1/L and vanishes when both films match. The observed change therefore has error at most (41/110 + 24/56)/L. For the retained change it is at most (48/56)/L. The smallest unrounded margins exceeded 0.00403549 and 0.00084200 respectively. The first bound certifies the observed sign at eight bits and above. The second certifies the retained sign at ten bits and above. Both are conservative.

The archive gives the original phase’s two integer numerators. Divide by 110 × 56 × L and 56 × L respectively. The last column counts half ties among contributing endpoints. We also checked all shared endpoints. None was a half tie. This exercise keeps the film and support fixed and models only scalar output rounding. It does not evaluate normal maps, compressed textures, hardware rendering or human visibility.
