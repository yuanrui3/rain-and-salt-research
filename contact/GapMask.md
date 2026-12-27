# When can we omit the boundary labels?

Once the [four-bit decision masks](GapReset.md) have been formed, a caller that guarantees the overlaps can join them directly. Each shared stamp uses the same ordered choices on both sides, with a singleton always in the first slot. Boolean multiplication needs only the masks. Four bits are still necessary for an individually addressable fixed-width decision with no coding across segments, because even one fixed pair of boundary types has 13 distinguishable outcomes.

The guarantee matters. At cap four, codes (0,2) force reading one and (2,4) force reading three. As separate singletons both masks set only the first diagonal bit. Multiplying them reports success even though their absolute reading sets are disjoint. The masks cannot validate the overlap. They also discard [probability information](GapLikelihood.md). The initial test used two different exact resets. We strengthened it to use different forced readings even before restricting the options. The output totals were unchanged.

The 13 masks are closed under all 169 products and associative on all 2,197 triples. The identity has both diagonal bits set. The all-zero mask absorbs every product. Order matters. All 56,203 compatible joins at cap two agreed with the absolute-coordinate calculation.

## Packing groups

Four consecutive masks give 13⁴ = 28,561 possible words. These fit in 15 bits, compared with 16 for four separate masks. Groups of one, two or three save no whole bit. For 1,024 masks the grouped stream took **480 bytes instead of 512**. The count and schema are known. No lookup table or executable bytes are charged. A final partial group uses the minimum fixed width for its length, with padding only at the end.

We tested every group through length four and both 1,024-mask sequences, including reverse-order queries and the final Boolean product. These are synthetic storage tests. An arbitrary sequence of masks need not correspond to a realizable trajectory. See the [plan](GapMaskPlan.md), [packing and join checks](gap_mask.py) and [results](gap-mask-checked.txt).
