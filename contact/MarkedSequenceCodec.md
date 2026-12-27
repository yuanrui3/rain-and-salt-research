# Indexing a sequence without building its response table

The [counting argument](MarkedSequence.md) gives a dense rank for the last depth as a function of every earlier choice. Use t=N−h+1 to label the current width and u=N−w+1 for the preceding width. Index N+1 denotes a constant shape and comes last. At each stage the number of shapes with positive width has the form αt+β for each t. Initially (α,β)=(1,0). Later these coefficients are the preceding A and B.

For a given t≤N, list predecessors by u, then their shape rank, then the relative shift. There are t+u−1 shifts per predecessor. The offset before block u is

    α Q(u−1) + (β+(t−1)α) T(u−1) + (t−1)β (u−1),

where T and Q are sums of integers and squares. At u=N+1 this offset still works because it counts only earlier positive widths. The constant predecessor itself contributes just one shape. A constant output drops all earlier information.

For the final absolute response, order by t, then floor and then shape rank. Each t permits t floors. Therefore the same offset formula with the multiplier t−1 set to zero and the final coefficients counts all records before a given final width.

To decode, locate each block by binary search. Quotient and remainder recover the earlier shape rank and relative shift. Given that shift, set whichever of the suffix start and prior floor can be zero to zero. If the decoder reaches a constant transfer, it can fill all earlier chunks with resets. This recovers one representative history, which can differ from the input while answering every final query identically.

At cap 255, 64 markers require 132 whole bytes including three padding bits. The reference stores coefficients for each stage and uses arbitrary-precision integers. Backward lookup needs at most one binary search per stage after locating the final block. Its memory and arithmetic costs depend on marker count and integer width. These sizes exclude temporary work and parameter storage.

[Tests](test_marked_sequence_codec.py) verified all ranks in the small table study, including alternate histories of the same response. The larger checks combined sampled ranks, sampled histories and direct replay through cap 65,535 and 64 markers. [Plan](MarkedSequenceCodecPlan.md) · [Codec](marked_sequence_codec.py) · [Widths](marked-sequence-codec.txt). Columns give cap, marker count, bits, padded bytes and padding bits.
