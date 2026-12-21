# Can the time of a recording change the later mark?

A player sees only the branch they chose. The [paired compression study](PairResults.md) had access to both normal maps at encoding. Here the writer receives just the current map and its own branch's previously decoded coordinates. The evaluator alone pairs branches. This is a synthetic diagnostic of storing the result of a time skip on the same inspected film. Publish the plan before producing visit results.

[Predicting from reconstructed samples](https://web.stanford.edu/class/ee398a/BookWiegandSchwarz.pdf#page=170) keeps encoder and decoder synchronized. [Inter-prediction for changing geometry](https://doi.org/10.1111/cgf.15278) has a substantial literature. Synchronization on one history does not guarantee the same answer on two histories with different observations. The [earlier preview experiment](../observations/README.md) changed numerical weather updates. Here every underlying physical and material value is identical at shared times. Only the records available to the predictor change. We claim no new coding method.

## One branch at a time

Use the uncompressed normals from [the stamp replay](trace.py) separately for analytic, table and neural materials. Compare two schedules, each with four observations.

- Early records 2, 3, 8 and 14 seconds.
- Late records 2, 7, 8 and 14 seconds.

The stamp occurs at 3 seconds in the treatment branch whether sampled then or not. At 8 seconds the mark persists and by 14 seconds both true fields are vertical. Check that uncompressed inputs at every shared time match exactly. Use all 221 sites including the border. Do not subsample sites or use the unchosen branch as a predictor.

Use the fixed north chart, outgoing Split transform, 238-byte field layout and four-bit packer from [the paired design](PairPlan.md). The reconstructed state is the two-component chart field, without re-encoding decoded unit vectors. Start the predictor at zero.

1. **Independent** stores the current chart coordinates at every visit.
2. **Commit** stores current coordinates minus its own most recently decoded coordinates and updates that predictor at every visit.
3. **Preview** forms the same second payload as Commit. It displays that reconstruction, then keeps the predictor from 2 seconds until encoding 8 seconds. Both branches commit at 8 and 14 seconds.
4. **Clear** behaves like Commit except that a map consisting entirely of exact vertical normals is represented by a reset to zero. The test uses only the current branch. It is forbidden to use the event label, the time or any tolerance in this decision.

Each record starts with one tag byte. Tag 0 specifies an absolute field, 1 a committed residual, 2 a residual that leaves the predictor unchanged and 3 an exact reset. The first three carry one field each. Independent uses tag 0 throughout. Otherwise the initial predictor is zero and the first record uses tag 1 unless Clear resets it. The decoder uses the stored tag. Supply the clock, grid, chart and transform separately and count every tag, including for Independent. No entropy coding, keyframe search, feedback from future observations or free anchor. Report actual stream lengths separately per branch. They do not measure the memory of the running decoder or game installation size.

## Decision and controls

At each shared time and each site compute the decoded stamped normal minus the decoded omission normal. Use RMS Euclidean vector length over sites for every score. The primary measurement is the distance between these two signed response maps at 8 seconds under Early versus Late on the analytic material. The proposed failure is a value above 10⁻¹² for Commit with Independent and Preview both at or below 10⁻¹². Require exact equality of the raw reference fields and agreement of each encoder with its byte-stream decoder. No pooling of fitted and analytic cases. Report Clear alongside these methods.

Report the same distance for every material at 2, 8 and 14 seconds. Also record per-branch predictor sensitivity as the distance between Early and Late decoded normals, to distinguish cancellation from branch stability. For each schedule separately also report endpoint error over both branches, signed response error against the uncompressed pair and RMS magnitude of the reconstructed response. At 14 seconds measure any nonzero response left after clearing. A schedule-independent reconstruction can still be inaccurate. For each time check the common plus differential error identity from the paired study. Report all failures, nonpositive z values, singularities and exact ties. A failed reconstruction in a primary cell leaves it unresolved. No change of threshold, time or method after inspection.

Test an invented static surface, two distinct intervening states, exact vertical detection, invalid tags, truncated or trailing data, a discarded observation, independent decoding and branch exchange. Verify every encoded residual by a second spatial writer and read each complete stream with an independent reader. Check that Preview and Commit give identical observations at the intermediate visit. Verify each decision using a separate direct calculation on the reconstructed normals. These tests concern numerical responses, with no claims about perception, prediction on unobserved terrain or physical change.

## A failed control before the replay

In [an invented four-map test](test_visit_boundary.py) the two spatial writers disagreed on a byte. The sequence used toy seeds 12, 9 and 6 followed by a vertical map. On the original machine the final Commit payload had byte 165 where the second writer gave 181 at offset 91, counting from zero after the tag. The high nibble encodes gradient coefficient 175, with signed values 3 and 4. The earlier committed codes at that index were 0, −1 and −2. Both readers agreed on the same stream. The problem arose when writing it. Floating projection can approach a rounding boundary from either side, so another machine may choose differently.

At a vertical target the exact chart is zero. In the ideal orthonormal Split basis, a prior committed code q with stored peak p contributes qp/7 to the predictor coefficient. At a fixed positive final peak P the ideal normalized residual is therefore −Σqp/P, summing only the committed history since the last reset or absolute replacement. The four blocks use separate peaks. Binary32 peaks are exact rationals. For the disputed coefficient [exact arithmetic](visit_boundary.py) gives 7/2. This calculation conditions on the stored peaks and says nothing about how accurately the projections selected those peaks.

Keep **strict byte agreement** through eight seconds. An earlier disagreement stops evaluation and leaves affected results unresolved. A later record cannot change that prefix. At the final exact vertical target, record every in-range ideal half step, both chosen digits and any failed byte comparisons. Use the original bytes for all measurements. If a terminal discrepancy consists solely of the two adjacent choices at proven half steps with identical headers, label that stream's terminal result as a failed replication and report its scores descriptively. Never substitute the second writer or claim verified terminal agreement in that case. Any other discrepancy stops the check. Clear resets carry no coefficients. For zero scale require zero ideal history. No rule here applies to near-vertical inputs.

Run `python hodge/test_visit_stream.py` and `python hodge/test_visit_boundary.py` from the repository root. The latter retains both adjacent choices from the failed fixture and tests tampering even when the two floating writers happen to agree locally. Run `python hodge/test_visit_score.py` to check the full score calculation on invented pairs with exchanged branches, identical schedules and a common error that cancels. None of these tests reads the stamp.
