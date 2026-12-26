# Can a lossless change of layout shrink a fully specified restart table?

This is a separate storage experiment on the published [32-bit common-heat table](../grid-cover/Results.md). Its baseline is 245,780 bytes for 30,723 records, with the last upper endpoint implicit. Keep the same encoder, record order, representatives, bit precision and two-byte cell saves. Do not use outcomes from the display experiment. Freeze before reconstructing any pond records for this layout.

## A structural observation

After a block ends at integer e, the next path starts after all transitions at or below e. Every remaining cut has floor at least e in grid units. In a successful [greedy construction](../grid-cover/construct.py), the next representative q is the floor of a remaining cut or the grid maximum M. The center path begins after all cuts strictly below q. The first remaining cut there has floor at least q, or there are no cuts left and the cap is M. The new upper endpoint is selected at or beyond the center path. At a cut lying in the same elementary grid cell the floor can repeat. Thus e ≤ q ≤ next endpoint, with equality allowed. The first representative is nonnegative. Test the full interleaving of representative, endpoint, representative, endpoint, omitting the final M. A violation rejects this interleaving. Preserve the failure and still check sorting of each column separately.

## Frozen layouts

Use a fixed-schema variant of Elias–Fano coding as described in [Vigna, Quasi-Succinct Indices](https://vigna.di.unimi.it/ftp/papers/QuasiSuccinctIndices.pdf). The contribution under test is the ordering of this particular table. No new integer codec is claimed.

Use one stream for interleaved values and a control with two separate streams for the internal endpoints and all representatives. Neither may reorder or discard duplicate values. Given n positive-length 32-bit words, choose L = floor(log2(2^32/n)). Write each word's L low bits in order, then a vector of n + 2^(32−L) − 1 bits. Set bit i + floor(word[i]/2^L) for each zero-based i. This fits even for the largest word and repeated values. All bits are least significant first, zero padded to the next byte at each stream end. Positions and sizes follow from the fixed schema and record count already known to both readers. No auxiliary index. Decode sequentially on load. Report both the payload and an optional wrapper costing four additional bytes for the record count, one for the precision and one for a layout tag. Charge the same wrapper to the raw comparator.

## Checks and decision

Run test_ordered.py and test_interleaving.py on invented inputs before any pond computation. Rebuild the fixed table from its certified cuts. Require 30,723 records, the original last endpoint and a byte-exact raw round trip. For each eligible layout require byte count from the formula, exact recovery by two readers, byte identity after re-encoding and identical raw bytes through the previous writer. Verify ordering by scalar inequalities as well as packed position differences. Report all costs and savings separately. A byte mismatch invalidates that layout regardless of size. A smaller verified payload answers the storage question only. Do not infer lower resident memory after expanding at load, faster queries, a smaller executable or a change in appearance.
