# Can the compressed map reveal a misplaced reference?

**For this synthetic compression test, replaying the encoder caught all eight exchanges that changed the winner.** But most of the 145 tested exchanges left no trace in those inputs at twelve seconds. Both facts matter when checking where a mark persisted after a time skip.

[Plan](ReplayPlan.md) · [The same 145 neighbouring pairs](Swap.md) · [Counts for every condition](reencode.txt) · [Code](reencode.py) · [Independent check](audit_reencode.py)

## When the check is valid

Suppose the evaluator has the exact slope changes used to create a compressed map and the original deterministic encoder. A file of site records has lost some of its location information. The evaluator can try a candidate assignment, run the same encoder again and compare the entire resulting byte stream to the original. A mismatch rules out that assignment under those assumptions. Equality may leave many possibilities.

This check only concerns the input to a known compressor. When the reference is an independent measurement, requiring it to reproduce a model’s output could discard evidence against the model. Keep the independent measurement and check registration with separate evidence.

## The twelve-second result

We held the predictions fixed. The reference was the stamp-minus-omission slope change on the same 221-site patch. Each fault exchanged the reference records of two neighbours with identical film readings at all nine visits. For the analytic material with outgoing edges, the 145 possible faults fell into three groups.

| What changed at twelve seconds? | Exchanges |
|---|---:|
| The input slope array was identical | 102 |
| The input changed but Direct produced the same bytes | 5 |
| The input changed and all three codes produced different bytes from their originals | 38 |

Cosine and Split each distinguished all 43 changed inputs. None of the eight changes of winner from the [earlier test](Swap.md) survived a requirement to reproduce all three original streams. Of the 102 exchanges with identical inputs at twelve seconds, 12 changed the input at another recorded time. Requiring all three streams at all nine times distinguished those 12 as well. **Ninety exchanges remained indistinguishable** because they never changed the input at any recorded time. The additional check requires keeping the earlier streams and knowing that the same exchange persisted across visits.

## Why a single code can miss a change

Direct stores each axis in its own block, with a peak and a quantized integer per edge. A swap here only permutes values within each block. The peaks stay fixed. If the two values on each exchanged axis fall in the same respective quantization bin, no stored integer changes. The [small control](test_reencode.py) exchanges 0.01 and 0.02 in a block with peak one. Both round to the zero level.

The cosine and split codes mix locations before rounding. A local exchange can therefore change coefficients elsewhere. Their success in this test provides no general uniqueness guarantee and does not establish better visual quality.

| Time | Material | Direction | Changed inputs | Same Direct | Same Cosine | Same Split |
|---|---|---|---:|---:|---:|---:|
| 12 | analytic | out | 43 | 5 | 0 | 0 |
| 12 | analytic | in | 43 | 5 | 0 | 0 |
| 12 | table | out | 43 | 5 | 0 | 0 |
| 12 | table | in | 43 | 5 | 0 | 0 |
| 12 | neural | out | 43 | 5 | 0 | 0 |
| 12 | neural | in | 43 | 5 | 0 | 0 |
| 8 | analytic | out | 55 | 3 | 0 | 0 |
| 8 | analytic | in | 55 | 3 | 0 | 0 |
| 8 | table | out | 55 | 2 | 0 | 0 |
| 8 | table | in | 55 | 2 | 0 | 0 |
| 8 | neural | out | 55 | 3 | 0 | 0 |
| 8 | neural | in | 55 | 3 | 0 | 0 |

The last three columns count matches **among changed inputs only**. Across the nine times, three materials and two edge assignments, 1,836 of 7,830 placements changed the input. Direct reproduced its bytes for 142 of these. Cosine and Split did so for none. Consequently no changed input survived the joint check of any two codes.

## A control using the third code

Can an evaluator compare Split with Cosine while checking location against Direct alone? There were four strict reversals with unchanged Direct bytes, all at twelve seconds with incoming edges.

| Material | Reversals before the check | Changed inputs passing Direct | Reversals passing Direct |
|---|---:|---:|---:|
| analytic | 20 | 5 | 1 |
| table | 19 | 5 | 2 |
| neural | 19 | 5 | 1 |

These are repeated comparisons on one synthetic trace. Neither the counts nor the unchanged placements estimate the rate of mistakes on real data. The point of the control is that reproducing a third code can still admit assignments that reverse a decision between two other codes.

## Why matching two encoders need not guarantee the order

Here is a separate constructed example after the stamp test. It concerns two fixed-step quantizers. The example does not use the three patch formats or their peak rules.

Take a two-site profile with one scalar per site, x = (11/12, 9/12), or its reversal. The first encoder rounds each coordinate to the nearest integer. Both orders produce (1, 1). The second encoder first takes coordinates in the orthonormal basis (4/5, 3/5), (−3/5, 4/5), then rounds to the nearest integers. Both orders produce (1, 0) in that basis, hence the same reconstruction (4/5, 3/5). The same two stored integer pairs are compatible with either profile.

| Original values | Sum of squared errors, first | Sum of squared errors, second | Smaller error |
|---|---:|---:|---|
| 11/12, 9/12 | 25/360 | 13/360 | Second |
| 9/12, 11/12 | 25/360 | 37/360 | First |

The two profiles straddle the perpendicular bisector of the two reconstructions while staying in the same rounding cell of each encoder. In general, the difference between squared errors is affine in the reference. Reproducing both encoders certifies a strict ranking only if the remaining possible references lie strictly on the same side of that bisector. The [exact calculation](test_reencode.py) checks both profiles. This is a limitation on generalizing the observed result.

## Reproduction

Run `python -B hodge/test_reencode.py`, `python -B hodge/reencode.py`, `python -B hodge/audit_reencode.py` and `python -B hodge/test_reencode_text.py`. The CPU test regenerates the original and exchanged 214-byte streams in one environment. It checks both blocks against a separate writer, including peaks, integer decisions and padding. It reuses results only for byte-identical input arrays. The audit exchanges components after scalar slope conversion, compares peak and integer tuples, and reconciles the unfiltered decisions with the previous report. These are finite examples with no cross-platform guarantee.
