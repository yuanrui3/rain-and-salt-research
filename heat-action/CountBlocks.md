# Packing blocks that cross a freeze boundary

The [liquid prefix](ActionBlocks.md) can use 46 bytes for a 32-cell block. One frozen cell raises that to 58. If liquid and frozen cells often share a block, a different trade can help. **Allow 47 bytes for every liquid block and spend 48 on a block with one frozen cell.** Locations and ranks both survive. A block with 20 or more frozen cells still costs 58.

Consider the same 32 × 32 [half-frozen patch](IndexedActions.md) with the lowest liquid rank and frozen rank zero. These totals cover the block payload alone. The 7,810-byte shared table, archive count, index and format choice are excluded equally.

| Scan | Frozen count per block | Liquid prefix | Count prefix | Fixed |
| --- | --- | ---: | ---: | ---: |
| Across rows | 16 blocks each of 0 and 32 | 1,664 | 1,680 | 1,856 |
| Down columns | 16 in every block | 1,856 | 1,792 | 1,856 |

The change costs 16 bytes in the first layout and saves 64 in the second.

Changing the code can even reverse which traversal is smaller. Leave row zero entirely liquid. In rows 1 through 30 freeze columns 0 through 19. In the last row freeze columns 0 through 7 and 20 through 31. Keep the same ranks as before.

| Scan | Frozen count per block | Liquid prefix | Count prefix |
| --- | --- | ---: | ---: |
| Across rows | One 0 and 31 with 20 | 1,844 | 1,845 |
| Down columns | Eight 31s, twelve 30s and twelve 1s | 1,856 | 1,736 |

The liquid prefix favors rows because one block is entirely liquid. The count prefix favors columns because twelve blocks have only one frozen cell each. The [tests](test_count_blocks.py) construct the arrays and check the emitted bytes. These are synthetic comparisons. They provide no estimates of typical savings or decode time.

## What is optimal here?

There are F = 20,289 frozen ranks and L = 2,781 liquid ranks. The number of blocks with k frozen cells is

    Mₖ = choose(32, k) Fᵏ L^(32−k).

If the reader already knew k, the ideal fractional cost would be log₂ Mₖ bits. The reader here has no such information. Require byte-aligned prefix words of at most 58 bytes. Minimize the largest excess in bits over that ideal for any block. Equivalently minimize the largest ratio 256ʷ / Mₖ, where w is the word length. This criterion treats even very unusual counts as important. It does not minimize expected size.

For a proposed ratio T, every word of class k has at most the largest width wₖ ≤ 58 satisfying 256^(wₖ) ≤ T Mₖ. Giving every word this maximum width minimizes the space it consumes in a prefix tree. At depth 58 the required slots are therefore at least

    Σ Mₖ 256^(58−wₖ).

A sum above 256⁵⁸ rules out the ratio, even if different blocks of the same count could have different lengths. Otherwise allocate consecutive ranges from shortest to longest. The start of each next range is aligned because all earlier ranges occupy multiples of its slot size. Thus the bound is attainable.

The first feasible T is 256⁵² / M₆, giving about 12.884 extra bits in the worst case. At equality the minimum slot fraction is about 0.983679. Requiring every ratio to be strictly smaller raises it to 1.017413. The [encoder](count_blocks.py) uses these widths.

| k | Bytes |
| --- | ---: |
| 0 | 47 |
| 1 | 48 |
| 2–3 | 49 |
| 4 | 50 |
| 5 | 51 |
| 6–7 | 52 |
| 8–9 | 53 |
| 10–11 | 54 |
| 12–14 | 55 |
| 15–16 | 56 |
| 17–19 | 57 |
| 20–32 | 58 |

Every count costs at most one byte more than its own rounded whole-byte width with k supplied. The encoder orders blocks lexicographically within each class by counting possible suffixes. The prefix identifies both class and rank. The example code reads concatenated complete blocks. It uses wide integer arithmetic and provides no random access index. The previous index reader assumes different prefixes and cannot decode this stream.

## Can the spare space recover 46-byte words?

The minimax solution is unique **if every count has one width**. Shortening even one entire class by one byte would exceed the remaining slots. Individual words allow more flexibility.

Let S be the unused slots at depth 58. Shortening a single all-liquid word from 47 to 46 costs 255 × 256¹¹ slots. At the same optimal worst ratio the largest possible number of all-liquid words of length 46 or less is therefore floor(S / (255 × 256¹¹)). This is **6.0125%** of all-liquid words. In comparison, the earlier liquid prefix gives 46 bytes to 47.4351% but allows much larger overhead on sparse frozen counts. Neither percentage describes how often a game would use those words.

The optional liquid-first variant shortens exactly that many lowest all-liquid ranks. It assigns them the first prefixes and shifts every other range by the additional slots. The remaining endpoints still align because every other word has at least 47 bytes. On the first patch the row payload returns to 1,664 bytes with the lowest liquid rank. It stays at 1,680 with the highest. The column payload remains 1,792 either way. The reader must know which variant is in use.
