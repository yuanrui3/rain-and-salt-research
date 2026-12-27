# Preserving an action when the skip is split

A [marked record](Marked.md) can be combined with earlier or later weather without restoring the depth table. Exactly one input to the combined history contains the optional action. Here an ordinary chunk is a clipped ramp, and the marked chunk is a rank. The caller identifies which is which. Two marked chunks are outside this model.

For two ordinary ramps, intersect the output interval of the first with the rising interval of the second. The overlap length is the new width. If it is zero, evaluate the second ramp at the first floor to get a constant. Otherwise the start and floor follow by translating the lower end of that overlap back into the first input and forward into the second output.

Use this calculation on the two baselines. If the result rises, the two endpoints tell us whether the action affects the left and right plateaus. If it is constant, test the last input. No effect there means none anywhere. Otherwise binary search for the first affected input. In either case the [rank formula](MarkedCodec.md) stores the result. A paired probe means one evaluation of the input marked record. Decoding the rank and applying ordinary ramps are separate costs.

Grouping chunks cannot change the response. Each branch composes functions in the original order, and equal paired responses have a unique rank. Order itself matters.

| Cap | Sampled triples | Maximum paired probes per merge |
|---:|---:|---:|
| 16 | 256 | 5 |
| 255 | 256 | 9 |
| 65,535 | 256 | 17 |

The [checks](test_marked_merge.py) compared both merge orders against direct tables through cap 8 and all triple groupings and marker positions through cap 4. At cap 4 alone that covered 396,900 triples. Both groupings also agreed on all sampled ranks and tested endpoints. These are operation counts. The [interval calculation](MarkedInterval.md) removes the paired probes entirely.

[Plan](MarkedMergePlan.md) · [Implementation](marked_merge.py) · [Counts](marked-merge.txt). Rows give check, cap, number of cases and maximum probes per merge.
