# Reading an exact final material label

For a fixed table of labels and a fixed number of marked choices, the [count](MarkedMaterial.md) gives an attainable record width. The decoder returns one possible history. This preserves every final label answer for that table. Two histories with the same record can disagree on depths or on labels after further weather.

## How to find the record

Give labels integer IDs in order of first appearance. Reserve one rank per constant answer. List the positions of changes between consecutive labels and sort the suffixes starting there lexicographically by ID. In the suffix starting at change i, end a word immediately after any change j ≥ i. Keep it only if its length j−i+2 exceeds the common prefix with the previous suffix. All suffixes with that prefix are contiguous, so this assigns each trimmed word exactly once, at its first occurrence in sorted order.

For cap N the word spans L = j−i+1 edges. Its normalized response block has size A(N+i−j)+B from the [depth codec](marked_sequence_codec.py), with (A,B) = (1,0) for zero choices. Summing over consecutive eligible ends needs only their count and a difference of prefix sums of j. Store cumulative block sizes per suffix. Two binary searches recover the suffix and end from a nonconstant rank, skipping empty intervals.

For encoding, trim the final ramp to its first and last changes. Add the number of trimmed leading edges to its input start, normalize the output floor to zero and encode the shortened ramp with the earlier history. Subtract the start of its width block to get the local rank. For decoding, reverse that offset and set the final floor to the chosen suffix position. This works because shifting the ramp into the chosen copy of the word preserves its entire label sequence, including the constant tails.

## What the index costs

With C labels and E changes, the seven arrays use N+1+C+5E+2 integer fields. This excludes the original table, symbol dictionary, scalar parameters, coefficients and working space. Offsets can be as wide as the record count requires. The Python prototype temporarily copies suffixes during sorting, potentially quadratic space. The record width alone cannot establish net storage savings.

The [tests](test_label_index.py) covered all ternary tables through cap three and up to two marked choices, plus injective controls. At cap three and two choices, 5,832 histories gave 1,620 depth functions before label merging. Every distinct label function occupied one rank and decoded correctly on every query. On the sampled 256-level synthetic tables the arrays ranged from 259 to 379 fields for normals, 715 to 1,045 for roughness and 751 to 1,069 for joint labels. The sampled checks through 64 choices agreed with direct replay and explicit word counts. These checks concern finite label queries only.

[Plan](LabelIndexPlan.md) · [Implementation](label_index.py) · [Results](label-index.txt)
