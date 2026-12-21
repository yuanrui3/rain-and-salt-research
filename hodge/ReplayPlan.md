# Does reproducing the compressed map catch a location error?

The [one-pair stress test](Swap.md) treated the evaluator’s record as independent of the compressed prediction. In a test of a deterministic compressor, the uncompressed reference may also be the exact input that produced the bytes. Then the input and output must agree. This follow-up asks how much that extra information can establish, without assuming that the same check applies to a separately observed surface.

The earlier errors and all 145 eligible neighbouring pairs are known. Freeze this check before re-encoding any exchanged reference. Keep all existing target fields, eligibility rules, placements, assignments, thresholds and score definitions. This is a retrospective test of the original CPU codec, with no new fits, data or groups.

## Two separate uses of the reference

If the target is an independent observation, never require agreement with a prediction to decide whether to include that observation. Leave every previous score as reported.

Only for an audit of the exact input to a known deterministic encoder, take the original three 214-byte streams as a record of the encoding. For each single neighbouring exchange regenerate the input by moving both branch records, computing both slope components and applying the same edge convention. Compare the resulting bytes of Direct, Cosine and Split with their own respective original bytes. Require complete equality of both peaks, both coefficient blocks and any padding. Use the same environment for original and exchanged inputs. Do not round input slopes, compare by a tolerance, change source precision or fit an encoder.

## Counts and interpretation

The primary case remains twelve seconds, analytic material and outgoing edges. Report how many of 145 exchanges leave the uncompressed encoder input identical, how many change it, and among changed inputs how many reproduce the original output exactly for each code. For each pair of codes, count changed placements passing both checks, and strict reversals among those. Report the unfiltered reversal count alongside it. Also report a control requiring the remaining third code alone. Keep all placements with identical inputs separately. Never call these resolved locations. Report eight seconds, both assignments and the other times and materials separately.

For the primary comparison check whether any single exchange reproduces all three streams and costs Split first place. Report the same question with the additional requirement that all three streams agree throughout all nine visits of that same material and assignment. Only consider it meaningful if all those bit streams and the time correspondence are actually retained. No claims of universal uniqueness, resolution below quantization, hardware reproducibility, costs on another renderer or detection of all faults.

## Validation

Compare the production writer against the independent transform and reader used in [the original check](test_trace.py). Distinguish exact input equality from byte equality. Compare individual peak and integer coefficient decisions on invented quantization cases, including exchanges invisible to Direct. Verify the reference exchange both before and after forming the slope vectors. Reconcile all unfiltered comparisons against [the recorded decisions](swap.txt). Verify the original byte counts, the unaltered input control, every post-exchange equality and the effect of requiring all visits. Do not replace a failed exact verification by a relaxed threshold. Report ambiguity or implementation dependence if independent arithmetic changes a quantization decision.
