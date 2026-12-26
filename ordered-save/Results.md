# Lossless packing of the common-heat table

The [comparison](Plan.md) keeps 30,723 records, 32-bit integers and two bytes per liquid cell. The final upper endpoint is implicit.

| Layout | Payload bytes | Wrapped bytes | Bytes saved | Payload reduction |
| --- | --- | --- | --- | --- |
| Raw | 245,780 | 245,786 | 0 | 0.000% |
| Columns | 146,444 | 146,450 | 99,336 | 40.417% |
| Interleaved | 138,763 | 138,769 | 107,017 | 43.542% |

Raw stores the two original columns at full width. Columns encodes those columns separately. Interleaved alternates representatives and upper endpoints in record order. An unordered stream is ineligible. The six-byte wrapper carries the record count, integer width and layout tag. Byte savings are identical with or without this wrapper.

Each reported layout reproduced every original byte after decoding. This is a storage comparison. Expanding the payload at load time can restore the original memory cost. The experiment does not measure speed or visual quality.
