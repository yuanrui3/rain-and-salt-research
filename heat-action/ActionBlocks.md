# What do two bytes per cell buy after a choice?

A pond save pays for a shared table once and a cell rank many times. First choose what the rank must preserve. Packing those ranks can then save space without changing the answer. The following comparisons concern synthetic cooling and a fixed observation grid. No game files were measured.

| What a saved rank must support | Liquid ranks | Shared raw bytes | Shared packed bytes | Fixed bytes per 32 cells |
| --- | ---: | ---: | ---: | ---: |
| One change per key without a pulse | 2,218 | 8,868 | 6,332 | 58 |
| One change per key for each action separately | 2,781 | 11,120 | 7,810 | 58 |
| One change per key for the pair of actions | 7,922 | 31,684 | 20,827 | 60 |
| One restored heat with at most two mismatched times per forecast | 30,723 | 245,780 | 138,763 | 63 |

The first three rows use [interval midpoints](Results.md). A key specifies forecast and time. Separate tests also distinguish the action. The paired test protects the [majority argument](README.md) for a deterministic function of both symbols under uniform heat. None specifies a maximum count of wrong timestamps. Their [packed sizes](BoundaryCost.md) follow from the counts. The last row uses a [different criterion](../grid-cover/Results.md), without a pulse, and stores [representatives as well as boundaries](../ordered-save/Results.md). Only that row's shared payload was packed and decoded on the original table.

The final column counts arbitrary groups of 32 ranks, including the 20,289 reserved frozen ranks. The width is the smallest integer b with 256ᵇ ≥ (20,289 + liquid ranks)³². A fixed-length base conversion attains it. With B complete blocks the packed payload is shared packed bytes plus B times the final column. A direct two-byte array uses 64B cell bytes. These totals exclude headers, partial blocks, indexing, working memory and code.

## A one-byte cost hidden by separate phase counts

Can a stream use fewer bytes for all-liquid blocks while remaining self-delimiting? Apply the [phase calculation](../phase-blocks/README.md) to the separate-action row. With L = 2,781 and F = 20,289, the smallest isolated byte widths are 46 for liquid, 58 for frozen and 58 for mixed. They cannot all be used together in a byte prefix code. Even if we exclude uniform-phase blocks from the mixed alphabet exactly, the fraction of prefix space required is

    L³² / 256⁴⁶ + ((F + L)³² − L³²) / 256⁵⁸ ≈ 1.142689.

Each 46-byte word rules out every 58-byte extension. The sum must be at most one. Under the paired-action row the corresponding widths 52, 58 and 60 do fit. The separate-action failure reflects byte rounding and the particular alphabet size.

## Keeping all nonliquid blocks at 58 bytes

Allow liquid blocks to take either 46 or 47 bytes. Let D be the excess number of 58-byte words required above capacity. Lengthening a liquid word frees 255 × 256¹¹ words of that size. Therefore at least ceil(D / (255 × 256¹¹)) liquid words must grow. That is **52.5649%** of possible liquid words, rounded. It is not a measured frequency.

The [codec](action_blocks.py) attains this minimum under these length restrictions. Assign the earliest liquid ranks to 46-byte words and the rest to 47-byte words. Start each longer range after every extension of the previous range. Index all other blocks by the first frozen position i. There are Lⁱ × F × (F+L)^(31−i) words in that group. Rank the liquid prefix, the frozen digit and the unrestricted suffix in that order. This leaves no duplicate ranks for liquid blocks.

The [integer checks](test_action_blocks.py) verify the capacity inequality on both sides of the minimum, exhaust small alphabets and round-trip concatenated blocks including both sides of the change in width. The construction preserves existing ranks. It cannot recover detail discarded while choosing a rank. Variable widths cost direct addressing unless offsets or an equivalent index are available. Wide-integer reference code gives no runtime or GPU performance guarantee.

For partial blocks and indexed lookup, see the [archive size calculation](IndexedActions.md).

A [frozen-count code](CountBlocks.md) reduces the one-frozen-cell case from 58 bytes to 48. It uses 47 bytes for all-liquid blocks and can reverse which traversal saves more space on the same patch.
