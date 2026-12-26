# What random access costs after a choice

Consider 1,048,576 pond cells using the [separate-action table](ActionBlocks.md). A direct two-byte array takes 2,097,156 bytes including its four-byte count. Packing each 32 cells into 58 bytes takes 1,900,548. A variable-width code can save another 388,354 bytes if all blocks use 46 bytes, or **add 4,862 bytes** if none can shrink. That overhead pays for an index. These are exact format sizes for specified inputs. No assumption about typical game saves enters them.

All three layouts store identical ranks. The 7,810-byte packed boundary payload is common and charged separately once. The table choice and format are supplied externally. The layouts exclude checksums, file system overhead and working space.

## Complete and partial blocks

Each rank has 23,070 possible values including frozen states. A fixed block uses one base-23,070 number. The [prefix code](action_blocks.py) uses 46 or 47 bytes for all-liquid blocks and 58 for everything else. All layouts use two bytes per remaining cell after the last complete block. The indexed layout stores the index immediately after the count. The final three columns give the indexed total if every complete block uses the indicated width.

| Cells | Index bytes | Direct | Fixed | All 46 | All 47 | All 58 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 512 | 0 | 1,028 | 932 | 740 | 756 | 932 |
| 513 | 0 | 1,030 | 934 | 742 | 758 | 934 |
| 544 | 1 | 1,092 | 990 | 787 | 804 | 991 |
| 1,056 | 3 | 2,116 | 1,918 | 1,525 | 1,558 | 1,921 |
| 1,048,576 | 4,862 | 2,097,156 | 1,900,548 | 1,512,194 | 1,544,962 | 1,905,410 |

Let s and e count 46- and 47-byte blocks. The indexed layout beats fixed width exactly when 12s + 11e exceeds the index byte count. In the largest row, 406 short blocks suffice if the others all cost 58. With only 47- and 58-byte blocks, 443 liquid blocks suffice. A liquid cell scattered among frozen ones saves nothing in this layout. A fixed-width alternative can address a block directly.

## The same pond in two traversal orders

Take a constructed 32 × 32 grid with the first sixteen rows liquid and the last sixteen frozen. Give every liquid cell the lowest liquid rank and every frozen cell rank zero. Scanning across rows gives sixteen 46-byte blocks and sixteen 58-byte blocks. Scanning down columns instead gives 32 mixed blocks. Only traversal changes.

| Traversal | Direct | Fixed | Indexed |
| --- | ---: | ---: | ---: |
| Rows | 2,052 | 1,860 | 1,669 |
| Columns | 2,052 | 1,860 | 1,861 |

Both indexed streams pay one byte for the second group. Changing the scan order saves 192 bytes here. With the highest liquid rank the same change saves 176 bytes. Traversal is supplied externally in this example. A file choosing a traversal independently for each patch would also need to convey its choice. No typical landscape or gain is implied.

## Index the savings

Store the cumulative bytes saved against 58 bytes per block before every sixteenth complete block, starting at block 16 with numbering from zero. Group zero starts at the payload origin. Given B complete blocks, there are g = max(0, floor((B−1)/16)) entries. Each uses the bit length of 192g, zero when g is zero. Concatenate the entries least-significant bits first and pad once to whole bytes. To find block i start at byte 58j minus the indexed saving relative to the payload origin, where j = 16 floor(i/16). Skip at most fifteen block prefixes. Read partial cells directly from the end.

A skip can often be decided from one byte. In this code a leading byte below hexadecimal 21 selects 46 bytes and one above hexadecimal 21 selects 58. Both length boundaries begin with that same byte. All 47-byte blocks therefore require further inspection. Compare subsequent bytes until the prefix distinguishes the ranges. This counts possible leading bytes, without assuming they occur equally often.

At the largest four-byte cell count, 4,294,967,295, there are 8,388,607 entries of 31 bits. The indexed total can reach 7,817,134,085 bytes. Cumulative savings fit even when absolute payload offsets exceed 32 bits. Use wide arithmetic when reconstructing addresses. These maximum sizes were checked arithmetically without allocating such a file.

## Can each entry use fewer bits?

Suppose every entry uses the same width and must by itself give the cumulative saving given its position and the cell count. Before m blocks, exactly k liquid blocks give every integer saving from 11k through 12k. For m ≥ 10 the union misses exactly 55 integers from zero through 12m. The gaps between successive ranges have lengths 10, 9, …, 1 and then vanish.

At the last entry m = 16g, so there are 192g + 1 − 55 possible values for g ≥ 1. The bit length of 192g − 55 equals that of 192g. Every positive multiple of 192 lies at least 64 above the largest power of two below it, since both are multiples of 64 and they cannot coincide. Thus the simple index attains the minimum common width under this restriction. Joint coding, varying widths or using the file length as side information could change the bound.

The [reader](indexed_actions.py) supports local access on trusted input. Its separate validator scans the whole archive and checks every entry against decoded positions. These checks do not detect a substitution of one valid archive for another. The [tests](test_indexed_actions.py) reconstruct the index independently, exercise every tail length and check prefix boundaries and malformed streams. A simulated index reader checks 123 width and bit-alignment combinations including addresses past four gigabytes. No timing, GPU or image quality result is implied.
