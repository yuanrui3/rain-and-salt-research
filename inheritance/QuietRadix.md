# How much of the saving comes from unused binary codes?

On the 12-bit grid with 65,536 cells, the [one-symbol comparison](QuietCodec.md) saves 20,690 bytes including the transition table. Encoding both fields in blocks of 64 reduces that advantage to **13,138 bytes**. Keeping the conversion array as well leaves 4,944 bytes. On the same grid with 4,096 cells, even the smaller table outweighs the saving at every block size tested.

## A tighter raw comparison

With n symbols per site and m sites, all nᵐ vectors must be distinguishable. The raw field must recover each state. For stable classes, take any two distinct vectors and pick a differing site. By [future distinguishability](QuietFuture.md), some suffix separates that site's readings. Applying the same suffix everywhere still distinguishes the two fields. This establishes a fixed-length lower bound without a probability model.

The bit length of nᵐ − 1 is both necessary and sufficient. Interpret the vector as a number in base n. For shorter blocks use this rule separately per block and round up to bytes only once after joining the bits. The whole-field bit difference compares the two minima before tables. It gives no timing or random access guarantee. This benchmark counts possible vectors, including starts that might never occur together in an actual environment.

## Results

Each row gives fractional bits, field size, block size, raw bytes, class bytes with transitions, class bytes with both tables and corresponding signed savings. Negative values mean the class encoding costs more. The bits rows give the whole-field raw minimum, class minimum and difference before tables.

```
3 4096 1 2048 1548 1557 500 491
3 4096 8 1664 1228 1237 436 427
3 4096 64 1624 1204 1213 420 411
3 4096 4096 1624 1201 1210 423 414
bits 12985 9511 3474
3 65536 1 32768 24588 24597 8180 8171
3 65536 8 26624 19468 19477 7156 7147
3 65536 64 25984 19084 19093 6900 6891
3 65536 65536 25969 19034 19043 6935 6926
bits 207745 152170 55575
12 4096 1 6656 9006 17200 -2350 -10544
12 4096 8 6208 9006 17200 -2798 -10992
12 4096 64 6152 8974 17168 -2822 -11016
12 4096 4096 6145 8967 17161 -2822 -11016
bits 49154 40646 8508
12 65536 1 106496 85806 94000 20690 12496
12 65536 8 99328 85806 94000 13522 5328
12 65536 64 98432 85294 93488 13138 4944
12 65536 65536 98307 85178 93372 13129 4935
bits 786456 650336 136120
```

Run `python -B inheritance/test_quiet_radix.py` for the [planned checks](QuietRadixPlan.md). The test verifies the integer inequalities for each width, exhaustively checks tiny alphabets and tests sampled blocks on both grids.
