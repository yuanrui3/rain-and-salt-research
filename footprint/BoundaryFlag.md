# One trusted bit replaced the equality map in this example

[Plan](BoundaryFlagPlan.md) · [Counts](foot-boundary-flag.txt) · [Codec](foot_boundary_flag.py) · [Checks](test_foot_boundary_flag.py)

Across 201 phases the two roughness codes matched only where the film was equal. An encoder with access to the film can check this and send a single bit confirming it. The decoder reconstructs the full 166-bit map by comparing codes. With the same [refinement schedule](BoundaryRefine.md), the extra cost fell from 358 to 193 bits in 198 phases and from 454 to 289 in three. The mean was 194.43 bits on top of the original 2,656 bits. All records decoded and certified both directions. Phase 100 needed 193 bits.

A single collision would invalidate that declaration. In that case the encoder sends zero and one flag for each pair of identical codes. No measured phase needed this path. We tested it separately with two constructed collisions. This format assumes a trusted encoder, known site IDs, known shared sets and a fixed shader. It does not authenticate the original film.

## Why the bit matters

Consider a constructed record in code units. At the earlier time one retained site has contrast 12.98, rounded from its two endpoints to a code difference of 12. Two departing sites each have contrast 0.98 with identical endpoint codes. At the later time only the retained site differs, by 7.02, with code difference 8. All other contrasts are zero.

The actual mean falls from 14.94/110 to 7.02/56. A false declaration hides both departing differences. The reader now bounds the earlier mean above by 13/110 and the later mean below by 7/56. Since 13/110 is smaller, the reader incorrectly certifies a rise. With the correct flags it requests more information. The example illustrates why a decoder cannot silently infer equality from codes alone.
