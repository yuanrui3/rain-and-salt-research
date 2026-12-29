# Packing 32 pond cells without a separate phase flag

This is a retrospective format calculation. Given the same integer ranks as a conventional two-byte array, how much space is needed for 32 cells? The decoder knows the layout and the number of blocks. It has no map of which cells are frozen.

Use ranks 0 through 20,288 for the [reserved frozen patterns](../normal-geometry/HeatReserve.md), followed by L liquid ranks. Even if a thin frozen cell and a liquid cell look identical, the ranks are distinct. The three choices of L come from the [sampled display](../endpoint-replay/Results.md), [continuous return display](../free-clock/Results.md) and [single-heat table](../ordered-save/Results.md). These choices differ in their guarantees. We compare each format only to storing its own ranks in two bytes each.

| Liquid ranks | All liquid | All frozen | Mixed | Two bytes each |
| --- | --- | --- | --- | --- |
| 2,218 | 45 | 58 | 58 | 64 |
| 8,082 | 52 | 58 | 60 | 64 |
| 30,723 | 60 | 58 | 63 | 64 |

All entries after the first column are bytes per complete block. The all-liquid sampled case saves 19 bytes out of 64. Even a mixed block saves six bytes in that layout. The finer single-heat table saves just one byte for mixed blocks. Only ranks are recovered losslessly. Any physical detail lost by mapping heat to a rank stays lost.

## Why no flag is necessary

Let F = 20,289 and B = 32. There are Lᴮ liquid-only blocks, Fᴮ frozen-only blocks and (F+L)ᴮ − Fᴮ − Lᴮ mixed blocks. With a fixed whole-byte length within a class, a class of K distinct blocks needs at least the smallest n with 256ⁿ ≥ K. This bound assumes arbitrary sequences of the allowed ranks. A restricted input distribution could do better on average.

Use base L for liquid-only blocks after subtracting F, base F for frozen-only blocks and base F+L for mixed blocks. Read the digits in cell order as a single nonnegative integer. For the mixed class reserve the full range of (F+L)ᴮ indices. This avoids a special ranking operation for excluding uniform blocks. The extra indices do not change the required byte length for these three layouts.

Process classes by increasing base. Give the first class an interval starting at zero. If the preceding interval ends at exclusive index E using m bytes, place the next interval at E × 256ⁿ⁻ᵐ for n bytes. In big-endian order this skips every longer word beginning with any earlier code. Each interval has length equal to the class base raised to B. Their total fraction of prefix space is the sum of those lengths divided by 256 raised to each respective byte width. The [integer tests](test_blocks.py) verify that this sum is below one for all three layouts. Thus all three class-specific lower bounds are attainable together, without an external phase bit.

The decoder tries the ranges in order, subtracts the start and recovers the digits by repeated division. It rejects a uniform sequence inside the mixed range. This detects noncanonical forms and truncated words. It does not protect against every corrupted byte.

## Where the saving can disappear

The comparison excludes the shared heat table, which is identical on both sides, and counts no file headers, indices or alignment. The sample code handles complete blocks only. A partial final block needs a separate rule. Reading a particular cell may require locating the block and unpacking several digits. For example, adding a four-byte offset per mixed block raises the single-heat payload from 63 to 67 bytes, above the 64-byte direct layout. The Python implementation uses wide integers. It provides no evidence of faster access or lower GPU memory use.

## Direct addressing or a sparse index?

The [fixed alternative](uniform.py) treats every block as a base F+L number regardless of phase. The byte length is the mixed column above. A block address follows from its index by multiplication. The [variable alternative](indexed.py) stores one four-byte payload offset per group of up to sixteen blocks. A lookup skips at most fifteen prefix ranges before decoding the requested block. It assumes trusted encoder output and does not check every skipped rank.

For a 512-cell example, all three formats include a four-byte cell count. The variable format also includes its four-byte offset. The table choice is supplied externally. A trailing partial block uses two bytes per cell in both implementations.

| Liquid ranks | Direct 16-bit | Fixed blocks | Indexed liquid | Indexed frozen | Indexed mixed |
| --- | --- | --- | --- | --- | --- |
| 2,218 | 1,028 | 932 | 728 | 936 | 936 |
| 8,082 | 1,028 | 964 | 840 | 936 | 968 |
| 30,723 | 1,028 | 1,012 | 968 | 936 | 1,016 |

For a group of sixteen blocks, the variable format wins only if shorter blocks save more than four bytes in total. With 2,218 liquid ranks, one wholly liquid block saves thirteen bytes before the offset charge. If every block is mixed, direct fixed-block addressing wins for all three layouts. The tests cover every composition of sixteen blocks across the three phase classes, with constructed ranks. No spatial phase distribution was measured. Both archive formats can still cost more CPU time than loading direct 16-bit ranks.

## Small archives

Let B be the number of complete blocks and W the worst block length in the chosen layout. The direct and indexed formats pay the same cell count and partial tail. The smallest possible byte saving from indexing and packing instead of storing raw 16-bit ranks is therefore

    (64 − W) B − 4 ⌈B/16⌉.

For 2,218 liquid ranks this is positive from one full block onward. For 8,082 it ties at one block and becomes positive at two. For 30,723 it loses with one through three blocks, ties at four and becomes positive at five. To see why the threshold persists, adding sixteen blocks increases the saving by 16(64−W)−4, which is at least twelve. Check the first sixteen positive block counts and the first subsequent group boundary. All three formats tie for fewer than 32 cells, because there is no complete block.

## What a local lookup can miss

A valid rank at the requested address does not establish that the address is correct. In a constructed 544-cell archive, cells 0 through 511 have rank 0 and the last 32 cells have rank 1. Replacing the second group offset with zero makes a local lookup at cell 512 return rank 0. The same offset points to a perfectly valid first block, so decoding that block alone cannot detect the mistake.

When importing an archive, [validate the entire byte sequence](validate.py) once before making local reads from the same immutable bytes. The check walks all complete blocks, verifies directory offsets, rejects unused or noncanonical ranks and verifies the tail and total length. The caller must provide the correct layout and liquid count. Changing one valid tail value to another valid value can still pass. These checks address structural consistency only.

## How much of the index cost is optional?

The four-byte entry is a design choice. Within a full group of sixteen blocks, store the number of bytes saved relative to sixteen worst-case blocks. The largest possible savings are 208, 128 and 80 bytes respectively. Each fits in one byte. At every sixteenth group store an absolute four-byte start instead. The following fifteen entries hold the savings of the immediately preceding group. Its size is known because only the last group can be partial.

The [exact set of possible group sizes](GroupSizes.md) permits a packed directory of 12 or 16 bytes per sixteen full groups, including the four-byte anchor.

This gives a second directory design with 19 bytes per sixteen groups instead of 64. For G groups its length is G + 3⌈G/16⌉ bytes. Group starts take at most fifteen extra byte additions to reconstruct. Finding a cell within the group still takes up to fifteen block skips. The [address test](test_uniform.py) checks the calculation against actual payload offsets. This is directory accounting only. At one group it changes nothing, and for all-mixed blocks it still costs more than fixed addressing.
