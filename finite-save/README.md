# Does rounding a shared table break a two-observation guarantee?

A [two-byte pond save](../forecast-branch/Results.md) can restore a single representative heat for three possible forecasts and guarantee at most two mismatched material observations in each forecast. The construction assumes exact table entries. The [protocol](Plan.md) asks what happens when endpoints or restored heats must be stored at a fixed precision.

## Rounding a boundary can cost an observation

**At 48 bits per table entry, the worst case rose from two mismatched observations to three out of 721.** Rounding only the restored heats kept the guarantee. Rounding only the record boundaries broke it. This distinction matters because the former changes the state restored by a record, while the latter can change which record gets loaded.

![At 32 and 48 bits the worst count stays at three as the affected fraction falls from about 7.38 millionths to 1.88 times ten to the negative eleventh.](rounding.svg)

The construction keeps 27,217 records and a two-byte code per liquid cell. The shared table stores one heat per record and one boundary between adjacent records. These results round both columns.

| Bits per entry | Packed table bytes | Worst mismatches | Heat range failing in at least one forecast |
|---:|---:|---:|---:|
| 16 | 108,866 | 9 | 22.22% |
| 24 | 163,299 | 4 | 0.2223% |
| 32 | 217,732 | 3 | 0.0007381% |
| 48 | 326,598 | 3 | 0.000000001884%–0.000000001885% |

Percentages describe length on a unit interval of synthetic initial heat. The first three are rounded. The last is an outward enclosure. Neither player frequency nor perceptual impact can be inferred from those lengths.

Across all 13 configurations the largest normal chord was **0.000524433487** and the largest absolute roughness difference was **0.002150927563** to twelve decimal places. Peak values alone therefore miss the change in how many observations can differ. Equal maxima do not establish equal shading at every site and time.

[All tables and exact witnesses](Results.md) · [Scoring code](reconstruction.py) · [Witness replay](replay_witness.py)

From the repository root run `python finite-save/evaluate.py` to regenerate the report and `python finite-save/check_report.py` to check its internal consistency.

The separate [grid design study](../grid-cover/README.md) asks whether choosing representable values from the start changes the minimum record count.

## Why a very small movement can matter

Consider six paths in increasing initial heat. At each of five boundaries, a different observation changes once. A code restoring path 1 covers paths 0 through 2 with at most one mismatch. A second code restoring path 4 covers paths 3 through 5. Place the boundary between the records at heat 0.49, exactly where path 2 changes to path 3.

Moving that boundary a little to the left sends part of path 2 to path 4. Moving it to the right sends part of path 3 to path 1. Both increase the worst error from one to two, even if the affected interval is tiny. This invented example explains why we measure both the worst error and the length of the affected heat intervals. The example uses no pond data.

A [count based on the failure lengths](EdgeCount.md) shows that at least 10,609 boundary movements contribute at 48 bits.

## Interfaces for reproduction

* A heat value has two rational bounds (low, high). Reuse a single tuple for each certified boundary wherever it appears. Distinct enclosures that overlap are ambiguous. For a known rational value use `layout.point`.
* Use the same ordered joint cuts as the [shared forecast cover](../forecast-branch/cover.py). A greedy block contains the first path index, a tuple of three identical center indices, and the last path index, all zero-based. Only the common heat, radius-two construction is used.
* `layout.ideal(cuts, blocks)` returns pairs of upper endpoint and reconstructed heat. `layout.convert(records, edge_bits, center_bits)` takes either a positive bit count or None for each column. `layout.active` identifies reachable indices. The last endpoint of one is implicit in storage.
* `segments.stream(cuts, records)` uses a single branch's cuts. Each output gives left and right heat bounds, reference path index and table index. The initial singleton is separate. The independent `segments.index` locates a heat by binary search.
* For each branch, store a list of simultaneous changes at each canonical cut. Each change contains a timestamp index, previous symbol and new symbol. `differences.delta(events, i, j)` returns each affected timestamp once, with the reference and restored symbols in order. `differences.verify` compares the result to independently indexed histories.
* Use the [existing registered material paths](../normal-geometry/state_replay_score.py) to evaluate reached symbols. In Python the material module imports the sibling normal-geometry module named score. Avoid shadowing that name with another study's scorer.
* `lengths.witness` returns a rational point inside the first maximizing segment, with a separate rule for zero. `lengths.bounds` compares two exact interval union methods before accumulating outward uncertainty. Exclude the singleton from length calculations.

From the repository root run the following invented controls.

```
python finite-save/test_layout.py
python finite-save/test_differences.py
python finite-save/test_lengths.py
python finite-save/test_field_check.py
python finite-save/test_end_to_end.py
```
