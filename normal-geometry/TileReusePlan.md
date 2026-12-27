# How much paired material is exactly repeated?

After verifying the fixed 45,100-byte format, use the same four synthetic fields independently. Treat the original stream as canonical. No sharing across fields, no changes to quantization, no learned dictionary and no holdouts. Tile order is pair then schedule, so each 1,100-bit late tile has one early tile.

Compare these exact storage options against the canonical stream, including all specified overhead.

1. Partition into unique whole tiles in first occurrence order. Store a 9-bit unique count (1–328), 328 fixed-width zero-based codes of width ceil(log2 count) with width zero for one entry, and the 1,100-bit dictionary.
2. Store each early tile in full. For each late tile use one flag. If identical to the early tile, stop. Otherwise use a 17-bit mask for the header and 16 site records. Include the full 12-bit header and full 68-bit records only where the mask differs.
3. Same schedule method with one 17-bit comparison mask and no initial flag. This charges 17 bits for identical tiles.
4. Combine a dictionary over early tiles only (8-bit count, 164 indices) with the flagged schedule method. Also add an indexed variant with 164 explicit 18-bit bit offsets to the starts of the late records, relative to the late payload. Require direct decoding of each pair from only those offsets, the early dictionary and its index.

Pad once to a byte with zeroes. Assume fixed known dimensions and a specified codec. Report bits and bytes, distinct early and overall tile counts, exact schedule matches, number of changed headers and changed sites. Report wins and losses per field. Require actual serialized payload, byte-identical recovery, independent count check and direct random queries in reverse order for the indexed variant. Test invented all-identical, all-distinct, changed header only and changed site only cases. This is exact reuse of the quantized bytes, not recovery of physical state or precision lost before encoding.
