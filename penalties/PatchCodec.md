# When do two fewer bits actually save space?

The [common depth record](PatchRange.md) uses 12 bits per label instead of 14 bits per direct depth. It also needs a table to recover a physical depth from that label. A stream carrying both bitmap tables first saves space at **11,026 depths**. For 4,096 depths it takes 8,904 bytes, versus 7,172 bytes for the direct stream.

| Table layout | Reader capability | Table bytes | First strictly smaller stream | Bytes at 65,536 depths |
|---|---|---:|---:|---:|
| Direct depth | Exact depth | 0 | — | 114,692 |
| Arrays | Decode | 4,312 | 17,250 | 102,620 |
| Arrays | Encode and decode | 8,624 | 34,498 | 106,932 |
| Bitmaps | Decode | 1,378 | 5,514 | 99,686 |
| Bitmaps | Encode and decode | 2,756 | 11,026 | 101,064 |

All four thresholds also begin permanent savings over the direct format for larger representable counts. Adding four depths increases the direct payload by seven bytes and the label payload by six. Checking each length modulo four therefore determines every crossing. The independent test enumerates through the last tie and beyond.

## What the stream reconstructs

Each of 2,464 groups maps to one physical representative. On the specified grid these representatives preserve frozen status exactly and both shading inputs to within one level for each tested forcing, solver, minute and starting rime. They can lose the original depth. The direct stream preserves it exactly.

Each stream begins with a four-byte little-endian count. The decoder reads representatives in ascending order. An encoder also needs the group starts, which come first when included. Each table is either a packed sequence of 14-bit indices or one bit per possible depth, with set bits marking entries. The payload follows, with 12 bits per group label or 14 per direct index. Fields use low bits first. Each table and the payload have independent zero padding to whole bytes.

The [check](test_patch_codec.py) compares a separate bit-plane implementation, verifies all grid assignments against scalar intervals and tests re-encoding. It rejects reserved codes, length errors and selected malformed tables and padding. These checks do not authenticate data or detect every substitution. Format choice, fixture, solver and rime are supplied separately. The comparison excludes lookup time and other state. It gives no game-wide compression estimate. A [grouped packing comparison](PatchRadix.md) tightens the direct baseline as well as the labels.

[Plan](PatchCodecPlan.md) · [Implementation](patch_codec.py) · [Results](patch-codec.txt)

Headers give layout, inclusion of group starts, table bytes, first saving and first permanent saving. Rows give number of depths, payload bytes, total stream bytes and direct bytes.
