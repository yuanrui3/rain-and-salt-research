# How many group sizes can occur?

Keep the [same directory anchors](README.md) and consider sixteen full groups. Each group contains sixteen complete blocks. There are fifteen relative entries after the first absolute four-byte address. Each entry represents the preceding group's saving versus sixteen worst-case blocks.

| Liquid ranks | Saving for i liquid and j frozen blocks | Distinct savings K | Bytes for fifteen savings | Total with anchor |
|---:|---|---:|---:|---:|
| 2,218 | 13i | 17 | 8 | 12 |
| 8,082 | 8i + 2j | 62 | 12 | 16 |
| 30,723 | 3i + 5j | 75 | 12 | 16 |

Enumerate nonnegative i and j with i+j ≤ 16. Every sum is attainable by filling the other positions with mixed blocks. Equal sums require only one symbol because the directory locates groups, not phases. The groups can be chosen independently when arbitrary rank sequences are allowed. Therefore a fixed whole-byte field recovering all fifteen savings needs to distinguish exactly K¹⁵ sequences. In each row the reported width n satisfies 256ⁿ⁻¹ < K¹⁵ ≤ 256ⁿ. Index the sorted sums from zero and pack the fifteen indices as base-K digits to attain that width.

This saves seven or three **directory** bytes relative to the 19-byte design per 8,192 cells. It assumes a fixed external layout and a four-byte anchor that fits. It does not exploit correlations with other anchors or the payload length. It excludes partial groups and any extra lookup structures. Recovering a single saving now requires radix extraction. No archive speedup, physical-state fidelity improvement or GPU savings were measured.

The [arithmetic check](test_group_sizes.py) also rounds each reserved prefix fraction upward to whole units of 1/256. The sums are 119, 174 and 59 units respectively. Each fits in 256 units, even with the unused mixed indices.
