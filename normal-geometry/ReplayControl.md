# Does the custom layout beat standard compression?

For archiving this small synthetic replay, **zlib on the original stream came within 22 bytes of the best result**. The two-anchor format offers a different advantage. It permits reading a pair without inflating neighboring records. The smallest tested general-purpose layout with that property expanded the original stream.

| Input and access pattern | zlib | bzip2 | XZ | Maximum pairs inflated |
|---|---:|---:|---:|---:|
| All 7,616 original bytes | 5,714 | 6,426 | 5,744 | 164 |
| All 6,266 two-anchor bytes | 5,692 | 6,394 | 5,700 | 164 |
| All raw records together | 5,985 | 6,349 | 6,024 | 164 |
| Groups of eight raw records | 6,321 | 7,587 | 7,612 | 8 |
| Individual raw records | 7,895 | 13,816 | 16,930 | 1 |

All totals include the network arrays and fixed site features. The last three rows retain those 4,172 bytes verbatim. Grouped sizes include 40 bytes of offsets for groups of eight or 326 for individual records. Compressing just the parameter and feature array took 3,854, 4,502 and 3,928 bytes respectively.

With the arrays stored verbatim, zlib on groups of eight came within **55 bytes** of the [two-anchor layout](FrostReuse.md). Direct access in that layout still requires validation, mask reads and evaluating the network. Pair counts measure decompression granularity only. We did not time either approach. All comparisons preserve a previously quantized prediction stream on 164 training pairs. Sizes do not estimate runtime memory or game installation size.

The [protocol](ReplayControlPlan.md) fixes all codec settings. The [recorded output](replay-control.txt) identifies Python and zlib. Python's bz2 and lzma interfaces do not report the linked library versions here. Run the [comparison](replay_control.py) for local counts. The [check](test_replay_control.py) tests exact reconstruction and byte accounting and prints any local size differences when run directly.
