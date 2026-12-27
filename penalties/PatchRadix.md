# A tighter baseline changes when the depth table pays off

With both bitmap tables, the [fixed-width comparison](PatchCodec.md) first saved bytes at 11,026 values. Packing only the direct depths more tightly pushes permanent savings out to **14,702**. Applying the same rule to the restart labels brings the threshold back to **10,501**.

| Label packing | Direct packing | Decode only, first / permanent | Both tables, first / permanent |
|---|---|---:|---:|
| Fixed | Fixed | 5,514 / 5,514 | 11,026 / 11,026 |
| Fixed | Grouped | 7,350 / 7,352 | 14,700 / 14,702 |
| Grouped | Fixed | 4,242 / 4,242 | 8,482 / 8,482 |
| Grouped | Grouped | 5,251 / 5,253 | 10,501 / 10,501 |

For 1,048,576 depths the grouped direct stream occupies 1,769,476 bytes. The grouped labels with both tables occupy 1,496,981 bytes. Only the direct stream retains every input depth exactly. The labels preserve the specified restart tolerances on the synthetic grid. A [shifted observation clock](PatchOffset.md) breaks the flag guarantee. Both formats include the four-byte length.

## Packing the unused codes

Five digits in base 2,464 fit into 57 bits, or 11.4 bits per label compared with log₂(2,464) ≈ 11.267. Four digits in base 11,017 take 54 bits, or 13.5 per depth compared with log₂(11,017) ≈ 13.427. These are the largest whole groups whose values fit in 64 bits. The reference implementation uses Python integers to stage the bit stream. The final short group uses just enough bits for its own alphabet and only the end of the payload is padded.

With group lengths a and b, adding eight times their least common multiple increases both payloads by whole bytes. Their difference therefore advances by a fixed amount within each length residue class. Comparing the first saving in every class gives the earliest win and the last length without savings. The independent check enumerates lengths past that last tie and separately reconstructs the payload bytes.

[Plan](PatchRadixPlan.md) · [Payload functions](patch_radix.py) · [Independent check](test_patch_radix.py) · [Results](patch-radix.txt)

Alphabet rows give symbol count, group size, group bits, average bits and base-two logarithm. Crossing rows give inclusion of group starts, label and direct group lengths, period, first win and permanent win. Each subsequent size row gives count, label-stream bytes and direct-stream bytes.
