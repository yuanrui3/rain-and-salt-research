# The rounded means kept their signs. Could the saved codes prove it?

[Plan](BoundaryBoundsPlan.md) · [All precisions](foot-boundary-bounds.txt) · [Calculation](foot_boundary_bounds.py) · [Endpoint checks](test_foot_boundary_bounds.py)

At eight bits, the [forward check](BoundaryBits.md) retained the roughness reversal in all 201 phases. Looking back from those codes, **none of the 201 records certified the reversal** under the interval test below. We could certify the reversal in every phase at 11 through 16 bits. At 16 bits, the codes alone still left 168 phases unresolved on whether any retained site increased.

| Bits | Reversal certified from codes | Reversal with equality information | Individual question unresolved from codes | Unresolved with equality information |
| --- | ---: | ---: | ---: | ---: |
| 8 | 0 | 0 | 201 | 201 |
| 9 | 0 | 1 | 201 | 201 |
| 10 | 17 | 200 | 201 | 201 |
| 11 | 201 | 201 | 201 | 201 |
| 13 | 201 | 201 | 201 | 186 |
| 16 | 201 | 201 | 168 | 26 |

At ten bits, knowing which paired sites had identical film raised the certified count from 17 to 200. Equal film with the same coordinates, phase and deterministic shader forces equal outputs. Matching codes alone cannot tell us that. The observed mean rose provably for every phase from nine bits onward using codes and from eight bits with equality information. Certifying the decrease at retained sites for all phases required eleven bits either way. No tested precision settled every individual question.

## What the test knows

Both variants know the shared sets and the site identities. For a code k and maximum code L, allow each original output to lie in the closed interval [(k − ½)/L, (k + ½)/L], clipped to [0,1]. The smallest absolute difference between two intervals is zero if they intersect and otherwise the gap between them. The largest is the distance between their farthest endpoints.

The later lower mean must exceed the earlier upper mean on the two observed sets. On retained sites the later upper mean must fall below the earlier lower mean. For the individual question, an increase is certain if at least one site’s lower change exceeds 10⁻¹². It is excluded if every upper change is at most that threshold. Every positive bound is at least half a code step, comfortably above this tolerance here.

These bounds permit simultaneous endpoint choices across sites and times. They include ties even where the rounding rule excludes an endpoint and ignore dependencies learned by the network. An unresolved case leaves the interval test inconclusive. It does not demonstrate two possible outputs of the fixed network. The [threshold sweep](BoundaryOffset.md) instead varies the quantizer while keeping the original outputs known. [How much precision must the sender add?](BoundaryRefine.md)
