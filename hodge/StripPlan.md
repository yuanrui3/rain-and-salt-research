# How much of the stored stamp is empty space?

The [214-byte comparison](Results.md) used fixed-length records. Direct stores the change in two slope components at their original positions. We already know that at twelve seconds only 56 of 221 sites change for the analytic stamp. Does the spatial arrangement of unchanged sites save bytes beyond the number of zeros alone? A transform that improves error at a fixed budget could make subsequent lossless compression harder.

This retrospective protocol fixes the comparison before repacking the trace. The only new question concerns storage of **already quantized** records. Recover every original byte, including both binary32 peaks. This preserves the original quantization error. It cannot restore detail lost before packing.

## Cases

Use the [original replay](Plan.md) with all nine times, both assignments and all three materials. Include Direct, Cosine and Split separately. They each have 412 four-bit coefficients but the block boundaries differ. Height uses another precision and is excluded. The primary case is analytic Direct at 12 seconds with outgoing edges. Retain the incoming assignment and eight-second cases as named checks. Report zero changes separately. Do not refit, change any precision, threshold small values or use an external support mask.

## Four reversible records

Each independently decodable record starts with a one-byte mode. Raw then copies the 214 original bytes. The three alternatives first store both four-byte peaks in order. Coefficient code 7 is zero. All other legal nibbles, including 0, must be preserved. Pack low nibble first, padding the final high nibble with zero when necessary.

* **Mask** transmits 412 occupancy bits in coefficient order, low bit first in 52 bytes with four zero pad bits, then all occupied coefficients. With K occupied positions this costs 61 + ceil(K/2) bytes.
* **Rank** is a stronger control for occupancy. Store K in nine low bits, followed by the rank of the occupancy mask among all K-subsets in increasing integer order. With occupied indices p₁ < … < pₖ starting at zero the rank is the sum of choose(pᵢ,i). This counts smaller masks by the largest bit where they differ. Use B = ceil(log₂ choose(412,K)) bits for the rank, zero when there is only one subset. Pad this little-endian header to a byte, then store occupied nibbles as in Mask. Cost is 9 + ceil((9+B)/8) + ceil(K/2) bytes. Arbitrary-precision arithmetic here measures storage, with no claim of fast decoding.
* **Strip** partitions each original block into contiguous equal-length strips. Direct and Cosine use 16 × 13 and 17 × 12. Split uses 20 × 11 and 16 × 12 in the original coefficient order. Only Direct has physical strips. Store one byte per strip, zero for empty, otherwise the first occupied index in the low nibble and one past the last in the high nibble. Concatenate the enclosed spans including interior zeros and pack once. For R strips and S enclosed positions this costs 9 + R + ceil(S/2) bytes.

Report all modes including expansions. For a deployable size estimate choose the shortest record, breaking ties in Raw, Mask, Strip, Rank order (mode bytes 0 through 3). Report both the 215-byte framed Raw and the original 214 bytes. No compression claim if the shorter alternative only beats framed Raw. Also charge a four-byte offset per selected record when illustrating indexed access, with the fixed-stride baseline needing no offset. One complete record must be decoded for a patch. The original material, time, assignment, code family and base surface are still shared. These are CPU payloads, with no claims about GPU sampling, package size, frame time or independent scenes.

## When can geometry win at all?

Because S ≥ K, Strip must have a strictly smaller positioning header than Rank before it can win. For Direct and Cosine this requires K from 66 through 346 inclusive. For Split it requires K from 76 through 336. To see the first cutoff, the rank widths at 65 and 66 are 255 and 258 bits. Adding nine bits for K gives 33 and 34 bytes. For Split the corresponding widths at 75 and 76 are 278 and 280 bits, giving 36 and 37 bytes. Symmetry and monotonicity of the binomial coefficients up to the midpoint give the other ends. These are necessary conditions. Interior zeros can erase any advantage. They apply only to the stated layouts. The archive includes every occupancy even when a win is impossible.

## Does position matter?

Compare Strip directly to Mask, counting every header. Separately measure clustering by uniformly permuting positions within each original block while preserving the full histogram. Never move values across blocks. No random draws are needed. In a block with N entries and K occupied, the probability that a specified set of m positions is empty is

    q(m) = choose(N−m,K) / choose(N,K).

For index j starting at zero in a strip of width w, the span covers j exactly when both the prefix through j and suffix starting at j contain an occupied position. The probability is

    1 − q(j+1) − q(w−j) + q(w).

Sum across positions and strips. Report the expected number of enclosed nibbles before padding, never round this expectation into a predicted byte size. A smaller observed span than the expectation alone says nothing about whether Strip beats Mask. Require both a strictly smaller observed span and fewer bytes than both Mask and Rank to call this a storage advantage from clustering in the primary case. A tie fails this criterion. No significance test or population inference.

## Checks

Use invented records first. Check every occupancy pattern on small strips against enumeration, malformed spans, peaks, nibbles and padding, and exact record boundaries. In the replay independently read the original nibbles and recompute all lengths and expected spans using a different counting argument. Decode every mode and compare bytes with the input before measuring. Any mismatch blocks reporting. Keep all three families and both zero and nonzero cases in the archive. No claims of optimal coding or savings over an existing package compressor.

Run `python hodge/test_strip_record.py` for the invented tests. The [independent reader](strip_audit.py) uses the complementary set to verify the rank. It checks the permutation mean by conditioning on r occupied positions in one strip. For r positive, the r+1 gaps between and outside occupied positions have the same expected length. Removing the two outside gaps gives mean span w − 2(w−r)/(r+1). Average this over the hypergeometric count, with zero span at r = 0. A valid stream is not an integrity check. For instance, a final high nibble of zero can be padding or a second real coefficient if the span header changes.
