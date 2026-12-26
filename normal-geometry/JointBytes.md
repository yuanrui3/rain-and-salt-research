# How much can the two input bytes share?

There are exactly **20,289** possible coverage and frost byte pairs in the real-arithmetic version of the [predicted coverage interface](../coverage/Plan.md) when both use the same thickness. A fixed-width record that preserves both codes for every such input requires 15 bits. This counts the interface over all nonnegative thicknesses and rime fractions in [0,1]. The dynamics might visit fewer pairs.

This argument does **not** cover the [reference-coverage replay](StateReplayResults.md). There the coverage and frost can come from different thicknesses. It also does not establish that two different codes produce distinguishable shading. In particular the coverage mask has plateaus.

## Count by coverage

Write s(t) for 3t²−2t³ after clipping t to [0,1]. For thickness x in millimetres and rime fraction r the two integers are

    j = floor(255 s(4x/5) + 1/2)
    k = floor((867/4) r s(5x/8) + 1/2).

For each j below 255, bracket the upper endpoint of its thickness interval by two rational numbers L and H. The [implementation](joint_bytes.py) bisects [0,5/4] forty times using exact fractions. For all 255 intervals it verifies that the lower point gives j, the upper gives j+1 and both give the same frost code K at r = 1. By monotonicity no thickness with code j can exceed K. The lower point actually attains it, so an excluded upper endpoint cannot create a spurious pair. For j = 255 take x = 8/5 where frost saturates at K = 217.

At the chosen lower point let A = (867/4) s(5x/8). For any integer k from zero to K, take r = min(1,k/A). This yields k, including the top code when A rounds upward. All chosen A are positive. Summing K+1 over j gives 20,289 pairs. Consecutive ranks within each coverage block suffice. Since 2¹⁴ < 20,289 < 2¹⁵, fourteen bits cannot distinguish them all.

## Independent count and scope

The [test](test_joint_bytes.py) starts instead at each positive frost threshold k−1/2 at full rime. It brackets the first thickness reaching that threshold using integer inequalities on a grid with step 2⁻³⁶ mm. Both bracket endpoints have the same coverage code. This is the smallest admissible j for k, and any larger j works by reducing rime. The resulting set agrees with the first enumeration. The test also verifies an explicit rational witness and both codec directions at every rank.

Four independently selectable cells have 20,289⁴ combinations and need 58 bits as a single mixed-radix integer. That still occupies eight whole bytes, the same as four uncompressed pairs. Bit savings require packing across boundaries and must account for lookup and indexing costs. The proof assumes exact coefficients and arithmetic. A floating-point implementation needs a range check before encoding. Reject out-of-range pairs without altering them.

Run `python normal-geometry/test_joint_bytes.py`.
