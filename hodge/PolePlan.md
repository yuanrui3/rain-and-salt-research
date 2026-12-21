# Does preserving exact vertical normals preserve the effect of a stamp?

The [constructed example](PoleWitness.md) shows a possible reversal. The empirical question is whether it occurs locally in the existing [recording replay](VisitResults.md) and whether the effect survives averaging over the field. This is a retrospective extension on a known trajectory. Publish this protocol and the invented checks before measuring corrected maps. No fitting or reserved groups.

## Fixed intervention

Reuse all 48 four-record streams from the [recording schedules](VisitPlan.md), with the same north chart, outgoing Split basis, assignments, order, clocks, materials and tags. Each writer sees only its branch. For every original normal, store one bit indicating that all three components equal (0, 0, 1) exactly. No thickness, tolerance, event label, comparison branch or future observation enters the decision. Treat these as flags for the input to compression, including when the input is a fitted model's own output.

Store 221 bits per observation in existing site order, low bit first, with three high pad bits set to zero. Charge 28 bytes even on an exact reset. Append four such blocks to each branch after its ordinary stream. The decoder receives the total length, the fixed four-visit format and the original shared settings. Compare three views.

1. Raw uses only the original stream, 956 bytes per branch or 718 for Clear in this replay.
2. Ignored pays 112 additional bytes, reads and validates all flags and displays the raw reconstruction unchanged.
3. Corrected consumes the same augmented stream as Ignored and replaces flagged display normals with the pole. Its predictor always uses the original reconstruction.

These are 1,068 or 830 bytes per branch with the flags. The equal-size comparison isolates using the information. It does not establish an advantage over reallocating those bytes to a higher-rate codec. Compare at all four visits on both schedules. The earlier recording study has one outgoing layout. Keep that layout fixed and do not mix in the paired codec.

## Decision before scoring

The primary cell is the analytic material under Commit on the Early schedule at eight seconds. The prespecified local reversal requires **the same site** to have exactly one flag, a reduction in endpoint RMS greater than 10⁻¹², and an increase in response error greater than 10⁻¹². One qualifying site suffices. No qualifying site fails the existence test on this cell, including an empty one-flag subset. Do not infer prevalence in other scenes. Report the number of such sites, the eligible count, and the first qualifying index in fixed order, if any. Report the overall response change separately even if it has the opposite sign.

For each branch pair use RMS over both endpoints and sites, and RMS length of the error in the signed stamped-minus-omitted response, each against the uncompressed pair. Per-site metrics use the same formulas on one site. For every material, rule, schedule and visit report both metrics before and after, unscaled. Split into neither, omission only, stamp only and both flagged. Within each group report counts of smaller, tied and larger response errors, the reversal count and the signed contribution to the full-field change in mean squared response error. Divide each sum by 221, including zeros for empty classes. Use 10⁻¹² absolute ties on distances, never round before comparison. Keep the 96 comparisons separate.

Verify byte and display agreement with the original streams, unchanged predictor behavior and exact Ignored agreement. Independently decode the original stream, build flags by scalar comparisons, check each byte including padding, and recover squared error changes from the cross term in [the derivation](PoleWitness.md). Check both endpoint and response sums and all decisions. Reject malformed masks. Any discrepancy in flags, invalid reconstruction, nonpositive vertical component, loss of the original replication or disagreement on the decision leaves the affected cell unresolved. Retain and describe failures. No claim about physical support, perceived quality, frequency in nature or game storage.
