# Can two complete normal maps share storage without changing a single byte after decoding?

The [paired experiment](PairResults.md) used 476 bytes to encode two full maps of shading normals. At twelve seconds a flat branch led Linear to encode the same field twice. At eight seconds the two branches contained different information. The [earlier storage test](SeekResults.md) needed the undisturbed map as side information. This test pays for both maps.

Test the **incremental** value of reversibly combining corresponding quantized coefficients across fields. A gain from just recording fewer zero coefficients is already available in the independent control. A repeated whole field is an easier case than a pair of changing fields. This is a retrospective extension on one inspected synthetic trace. Freeze before repacking it. No new fitting, change of normal representation or tuned rate selection.

## Primary decision

Use the Linear representation with outgoing Split edges on the analytic material. Sum indexed record bytes over **3, 7, 8 and 10 seconds**, the four times already distinguished in the [geometric comparison](DecoderResults.md). Repack each time independently, preserving random access to that visit. No dictionary, previous visit, separate base texture or free per-record parameters. Require exact reproduction of every 476-byte payload. Require strictly fewer total bytes than **both** independent support coding and raw DEFLATE, paying all tags, rounding and index entries below. A tie fails the claim. Preserve a loss even if another material or spatial code wins.

Report the three totals, fixed indexed baseline, signed byte savings against each, and counts of wins, ties and losses by visit. Give individual costs at all nine times for this same case. Report a fourth control that allows the same choice of three simpler transforms and pays the same one-byte charge but excludes the fourth transform. A win over the independent control alone does not establish a benefit from that fourth transform. Report the number of blocks choosing each mode.

For context include every one of the 810 [original cases](PairPlan.md), with the same times, materials, spatial transforms, assignments and normal representations. Group totals and per-record decisions by representation and spatial transform, separating the four times above from the other five. Also report the aggregate over all records as bookkeeping. The five representations are alternatives, not five maps a game must ship. No pooled result overrides the primary test.

## Bytes

A record has two 238-byte fields. Each has four blocks of lengths (220,192,13,17) for Split or (208,204,13,17) otherwise. Each block starts with a four-byte peak followed by four-bit digits in low-nibble-first order with zero padding in the final unused nibble. Original digits 0 through 14 represent signed integers −7 through 7. The new stream retains all eight peak byte strings in field order, even when equal. Sizes, field order and all decoder choices other than transform modes are fixed by the original comparison and the chosen format.

Encode signed coefficients as residues modulo 15. For a block of length n with k nonzero residues store k in one byte. With occupied indices i₁ < … < iₖ starting from zero, let R be the sum of binomial(iⱼ,j) over j from 1 to k. Encode the k residues, minus one, in base 14 in index order, first most significant, giving V. Write R × 14ᵏ + V in the smallest fixed number of little-endian bytes covering all binomial(n,k) × 14ᵏ possibilities for this n,k. For k = 0 there is no rank byte. Independent support coding uses this rule on all eight unmodified blocks with no transform tag.

For each pair of corresponding blocks with residues x,y choose among

1. (x,y)
2. (x,y−x)
3. (x,y+x)
4. (x+y,x−y)

All operations use residues modulo 15. The fourth transform is reversible because twice 8 is one modulo 15. Multiply the sum and difference of the two output residues by 8 to recover x and y. This transform can exploit mixed signs of repeated coefficients. It acts on quantized integers and never assumes equal physical peaks. Select minimum total encoded bytes for each block pair, breaking ties by the listed order. Charge one byte per record for four two-bit choices, first choice least significant. Store the eight peaks followed by the four pairs of blocks, first component then second. For the three-transform control reserve the same byte.

Each variable record has a four-byte start offset with the file length known. For the independent, three-transform, four-transform and DEFLATE systems use verbatim storage whenever the proposed payload is at least 476 bytes. Exactly 476 signals verbatim and needs no tag. Also report the fixed 476-byte record with and without offset. Use the [same compressor settings](seek.py) and retain the runtime version and compressed bytes for replay. Compare each system separately. No free choice between different systems per visit.

## Checks

Validate all 225 residue pairs under every transform and exhaustively invert short support codes including empty blocks. Check the byte widths independently with integer inequalities. Reject invalid counts, ranks, truncated and extended records, and invalid padding in original blocks. In a synthetic example require the fourth mode to beat each simpler mode and include a case where its mode byte costs more than independence. Verify the full writer on constructed normals before repacking the trace. For actual records verify exact decoded byte equality, recover every indexed record by offset and compare the normal errors to [the original scores](pair_scores.txt). Check winning lengths and transform ties separately from the encoder. Preserve compressed streams if local DEFLATE output differs and report any discrepancy. No timing, image visibility, package size or hardware texture sampling claim.

## Reporting conventions and reproduction

In the archived tables use mode IDs 0–3 in the order above. Count selected modes only for actually compressed records. Report the number of raw fallbacks separately. Report each signed saving as comparator bytes minus four-transform bytes, positive if four transforms take less space. Check all five original error terms to absolute tolerance 10⁻¹². Archive offsets separately within each nine-visit sequence, with fixed chronological order and a known end. The original decoder is given the representation name just as in the [earlier protocol](PairPlan.md). No choice among the five representations is transmitted. The [independent length check](fold_check.py) uses equality and opposite signs directly on the original signed integers. In their range no nonzero multiple of 15 can be the sum or difference.

The constructed checks run without touching the measured trace.

```sh
python -B hodge/test_fold.py
python -B hodge/test_fold_archive.py
```

After publishing this protocol, create the archive and read it back. Keep the first candidate file for comparisons across compressor versions.

```sh
python -B hodge/fold_archive.py compress > hodge/fold_candidates.txt
python -B hodge/fold_archive.py verify > hodge/fold.txt
```
