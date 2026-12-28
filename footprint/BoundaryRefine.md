# How many extra bits establish the two mean directions?

[Design](BoundaryRefinePlan.md) · [Counts](foot-boundary-refine.txt) · [Encoder](foot_boundary_refine.py) · [Independent decoder](test_foot_boundary_refine.py)

The [eight-bit records](BoundaryBounds.md) preserved both signs in this synthetic example but did not certify them. Starting from the same bytes, we asked what additional information would let a reader establish that mean roughness contrast increased on the changing set and decreased on the retained set.

All three schedules certified both inequalities in all 201 phases. The third needed **358 additional bits in 198 phases and 454 in three**. The original phase needed 358. The records begin with 332 roughness bytes, or 2,656 bits. The reported savings apply to extra audit information only.

| Schedule | Minimum | Median | Mean | Maximum | Mean if the map is known | Phases stopping after 2 / 3 passes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All endpoints | 664 | 996 | 976.18 | 996 | 976.18 | 12 / 189 |
| Unequal film | 426 | 426 | 427.94 | 556 | 261.94 | 198 / 3 |
| Unequal film, then retained | 358 | 358 | 359.43 | 454 | 193.43 | 198 / 3 |

The baseline adds three bits at each of 332 endpoints, or 996 bits. A refinement bit selects one half of the current interval. These nested cells differ from a fresh eleven-bit encoding. We count bits before byte padding. Each decoder knows the shared sites, their traversal order and the schedule. The interval test itself tells the decoder when to stop.

**Why 358?** The map costs 166 bits, one per shared site at each time. It records which paired films are equal. With that information, the original eight-bit intervals already establish the observed increase. Each pass therefore needs only 96 bits for the two orders at 24 retained unequal sites at both times. Two passes add 192 bits. Three phases need another 96 bits.

The encoder takes the upper half on a midpoint tie. The decoder checks closed intervals and sees only the original codes, site identities and refinement stream. The tests pack and unpack each stream, reconstruct both bounds independently and check enclosure against separate material calls. They also test truncated streams, extra bits, clipped intervals and tied examples that exhaust all eight passes without a decision.

Equal film implies identical output only because each comparison holds the site, shader and phase fixed. The decoder rejects an equality flag when paired codes differ. It cannot authenticate that flag when codes match. The map therefore requires trusted simulation state. [A checked one-bit declaration](BoundaryFlag.md) can replace the full map on these records. This is an audit of one material comparison, without a claim about game storage, optimal coding or individual sites.
