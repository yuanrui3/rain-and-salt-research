# Saving a known field for byte-only replay

For 65,536 synthetic cells on the grid with 12 fractional bits, a packed field takes **85,806 bytes** including the transition table, compared with 106,496 bytes for a fixed-width field of exact grid indices. At 4,096 cells the table costs more than the saved bits. This example preserves every future midpoint decision for either binary goal. It discards the physical difference between some starting states. [Intermediate goals](QuietGoals.md) can also break the decision guarantee.

## What the code stores

Assign each cell its [stable future class](QuietFuture.md). All members give the same decision and their successors agree in class under each allowed goal. Induction gives the same decisions under every finite sequence of these goals. Raw states 1 and 2 share a class on the finer grid. Their difference could still matter to another observation or another update rule.

Pack consecutive class indices low bits first, padding only the final byte with zeros. The table starts with a two-byte class boundary for the high decision. Each class then has two entries, one per goal. Each entry occupies one byte on the coarse grid or two bytes on the finer grid, little endian. The update streams packed indices through this trusted table. A separate optional conversion array assigns one entry of the same width to each possible initial state. A shared goal applies to the whole field in this implementation.

The raw comparison uses the smallest fixed width per cell. There are 4,097 possible values including both endpoints on the finer grid, so each raw index needs 13 bits. A joint encoding of many raw cells could do better. The [block benchmark](QuietRadix.md) measures the difference. Neither side pays for a file header, code, alignment, goals or temporary processing memory. The result is a byte count, with no performance measurement.

## Counts

Main rows give fractional bits, classes, bits per class, transitions, table bytes, bytes with conversion array, first strictly smaller field sizes in cells without and with that array, and the first two indistinguishable raw indices. The two following rows give cells, raw bytes, compact bytes with the transition table and compact bytes with both tables. The first strict saving can be followed by a tie due to rounding.

```
3 5 3 10 12 21 101 173 0 1
4096 2048 1548 1557
65536 32768 24588 24597
12 971 10 1942 3886 12080 10364 32215 1 2
4096 6656 9006 17200
65536 106496 85806 94000
```

Run `python -B inheritance/test_quiet_codec.py` for the [planned checks](QuietCodecPlan.md). These cover every state and both goals, independent rounding, packed sequences, invalid class values, lengths and padding, and a direct search for the first saving. The table and field dimensions are assumed known and trusted.
