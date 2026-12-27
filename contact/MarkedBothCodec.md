# A dense index for both unit actions

At cap 255 the [three-way response](MarkedBoth.md) has 49,777,020 possibilities. The index needs 26 bits. If each record starts and ends on a byte boundary it takes four bytes, including six padding bits. The 26-bit field has 17,331,844 unused values.

Order constant baselines first. List the unchanged constants, addition-only suffixes, subtraction-only prefixes and finally the interior floors supporting both directions everywhere. Index a prefix by reflecting the corresponding suffix about N. Caps zero and one have one and four constant forms respectively.

For each positive width w, put d=N−w. Order blocks by increasing d. Inside a block choose the left and right extensions in order from neither to prefix to suffix. Omit combinations with more than d extensions. Let a be the first rising input and c the floor. For each prefix extension on the left increase the lower bound of a from zero to one. For one on the right decrease the upper bound from d to d−1. Suffix extensions do the same for c. These independent bounds leave a rectangle of allowed values. Order a first and c second.

Summing the width counts in [the derivation](MarkedBoth.md) lets the decoder find d by binary search. It then skips at most nine rectangles. A division and remainder recover the coordinates within the chosen rectangle. No inverse table is needed.

The [checker](test_marked_both_codec.py) tested every index against reachable triples through cap 10. Through cap 65,535 it also checked the first and last rank of every rectangle at four specified caps. At each of those four caps it sampled 256 ranks for direct clipped replay at boundaries and random initial depths. [Plan](MarkedBothCodecPlan.md) · [Index](marked_both_codec.py) · [Results](marked-both-codec.txt). Columns give cap, count, bits, unused values, padded bytes and padding bits.

A larger [dose query](MarkedDose.md) exposes distinctions that neither unit action can detect.
