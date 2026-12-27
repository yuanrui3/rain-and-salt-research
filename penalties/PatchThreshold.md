# What changes when the encoder knows the next warm spell?

For the [two-hour melt probe](PatchReset.md), a single bit suffices to predict final frost and registered roughness if the encoder knows the heating rate. If only the decoder knows it, a deterministic record needs **10 bits for 1,024 possible depths** to meet a one-level worst-case tolerance for either output. Over continuous depths and heating rates, no finite set of messages can meet that uniform tolerance.

## Why the information changes

Let x be depth in mm and v the heating rate in mm/h, each in [0.98,1.02]. Initial rime is one. After an hour of heating, ice survives exactly when x > v numerically. Equality clears rime. If the ice melts, liquid heat is at most 0.04 mm. The next hour cools at 2 mm/h and removes that reserve in at most 0.02 hours, so final depth is at least 1.96 mm. Both coverage and the depth factor in frost are saturated for either outcome.

A reset gives final frost zero. Otherwise the surviving byte is the rounded value of 216.75 exp(−0.46−0.12 T(v)), where T is the air temperature used to produce v. It decreases with v and takes only values 53 and 54. Each is at least 18 roughness levels from clean ice at centre 0, phase 100, on both materials. Thus a shared prediction cannot be within one level of both outcomes.

If any two depths share a message, a query between them forces those opposite outcomes. On the finite grid of M depths, the M−1 adjacent midpoints already distinguish every pair. Hence M distinct messages are necessary. A depth index attains this count. On a continuum the same argument separates any two distinct depths. This is a direct comparison argument for deterministic worst-case prediction. It does not require that real weather concentrate near a threshold.

If both sides know v, send the comparison bit. The decoder knows the forcing law, initial rime, cooling event, observation time, material and site. It reconstructs the final byte and roughness exactly. A single message cannot distinguish both outcomes even at one interior query. This bit does not support arbitrary subsequent queries or reconstruction of a complete physical state. A [window analysis](PatchAdvice.md) covers partial forecasts and optimal decisions under a message budget.

## Selective access to the original depth

We also tested the uniform full-range depth fields from [the snapshot study](PatchPair.md). For each query a decoder can request the comparison bit when the depths assigned to its code include both outcomes. The original depth must remain accessible somewhere.

| Depth field | Occupied codes | Mixed code/query cells | Wrong decisions without help | Requests with grid support | Requests with interval support |
|---|---:|---:|---:|---:|---:|
| 8 bits | 8 | 1,016 | 39,890 | 155,940 | 157,060 |
| 9 bits | 14 | 1,010 | 20,252 | 78,024 | 79,064 |

The table covers 1,024 depths × 1,023 rates, or 1,047,552 pairs. Both fields reached 54 levels of frost error without help. Both request policies eliminated every wrong decision. Interval support checks the whole quantization cell within the depth domain. Grid support uses just the allowed discrete depths. Counts exclude framing, the query itself, shared data and retaining the source. They are exhaustive pair counts, with no frequency interpretation.

The [independent check](test_patch_threshold.py) groups rational grid positions by code. It also runs the continuous transition at every pair through M=64 and on the two depths straddling every query at M=256 and 1,024. Scalar waves verify the roughness separation.

[Plan](PatchThresholdPlan.md) · [Computation](patch_threshold.py) · [Results](patch-threshold.txt)

The header gives surviving byte extrema and minimum roughness gaps for neural and analytic shading. Rows give depths, rates, method, occupied base messages, mixed cells after any answer, maximum within-cell frost range, wrong decisions, maximum frost error and extra comparison bits over all pairs. The aware row counts its one bit per pair in the final column. Exact depth is a reference, index is a finite grid label.
