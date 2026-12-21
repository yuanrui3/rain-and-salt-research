# Does ordinary compression explain the saving?

The [lossless result](StripResults.md) compared variable records to fixed 214-byte codes. That leaves an obvious alternative. A conventional compressor can also skip long stretches of unchanged values. It can even exploit repetitions between visits if we accept a larger read for a single visit.

This is a retrospective control on one synthetic stimulus. The four-mode sizes are already known. Freeze this protocol before compressing any of its records with DEFLATE. The unit of comparison is an archived change in shading, conditional on an available unstamped surface. The surface and clock are still shared. There is no prediction of unobserved times.

## One visit at a time

Keep every case from the [original storage protocol](StripPlan.md). Use exactly its 214-byte input, including both scales. The primary comparison is the sum over the same 36 **nonzero Direct** records. Reproduce the previously selected indexed total first. Compare to independent raw DEFLATE with a fixed-length fallback. Store compressed data only when strictly shorter than the original. Since the original length is known, a payload of that length means verbatim. A shorter payload means compressed. Charge four bytes for each start offset in both systems. The last end is the known file length. No extra mode byte for DEFLATE. The four-mode stream retains its original mode byte.

Claim an incremental benefit only if the four-mode total is strictly smaller than the conventional total. Report the signed byte difference and the per-record win, tie and loss counts. Keep all zero records separate here. Repeat descriptively for Cosine and Split. A lower total than fixed storage alone cannot establish this claim.

## A visit inside an archive

Take one family, material and assignment at a time. Concatenate original records in chronological order at 2, 3, 7, 8, 10, 12, 13, 14 and 16 seconds. Use all nine including zeros. Compare fixed groups of one, three and nine consecutive visits from the start. Restart the conventional compressor at every group. The same strict fallback applies to each whole group. Store one four-byte offset per group. The group size, format and number of visits are shared, so ordinal lookup needs no search. Do not pool dictionaries across trajectories. These are alternative encodings of an offline archive. Grouping future visits is unavailable to an online predictor.

For each family aggregate over its six sequences. Report total stored bytes and the exact mean and maximum payload fetched for a uniformly selected single visit under a whole-group read policy with no cache. Exclude the resident index from fetched bytes. For comparison include fixed-stride records with no index and the original four-mode records with one offset per visit. Count bytes of the complete payload even when a prefix decoder could stop earlier. These are costs under the stated policy, not hardware traffic, measured latency or a minimum read bound.

## Reproduction safeguards

Use Python zlib with level 9, DEFLATED, window bits −15, memory level 8, default strategy, one input call and a final flush. Record compile and runtime versions. Archive the exact compressed candidate bytes as hexadecimal, even on fallback. On any decoder verify end of stream, no unused or unconsumed data and exact original bytes. Rebuild the candidate sizes, decisions and full index from these records. On the producing build check exact recompression too. Other compressor builds might emit different legal streams. Label any discrepancy and keep archived and regenerated sizes distinct.

Before scoring, test empty-looking, repeated and incompressible invented payloads, corrupt offsets, truncation, trailing data, strict fallback ties and all nine lookups. Independently sum expected read costs by enumeration and by weighting each stored payload by its visit count. Reject any mismatch. No conclusions about the best compressor, an engine package or installation size.

[Archive reader and writer](seek.py) · Run `python hodge/test_seek.py` for 108 [invented lookups](test_seek.py). Reject malformed boundaries where detectable. The framing supplies no checksum, so agreement with the original record is checked separately.
