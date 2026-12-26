# Can a few extra bits reduce average shading error at a fixed worst case?

Freeze before evaluating any risk or weight codes on the pond. The question follows inspection of the [sampled display results](../endpoint-replay/Results.md), particularly the 88 differing observations in a record at −3 °C. Keep that study unchanged. The new estimand is mean squared error over a declared mathematical measure.

## Inputs and predictions

Reconstruct the same 2,218-record table on the 32-bit grid with 8,868 shared bytes. Use the entire initial liquid heat interval with zero rime, three fixed cooling forecasts, 721 ten-second observations, canonical material fields and sixteen registered sites as in the sampled display study. Require identical record count, nonaligned cuts and at most one change for each forecast and time within a record. Confirm the peak radii against that report. Use a single global cap R per channel from the unrounded maximum of all two-target radii across the three branches. Keep the caps fixed across the following predictions.

* Midpoint uses equal weights as in the original display.
* Bit 1, Bit 4 and Bit 8 use the [constrained weighted prediction](README.md) with the nearest representable probability on the inclusive uniform grid q/(2^bits−1). Ties round upward. Report all widths even when they hurt risk.
* Oracle uses the constrained weighted prediction with the exact cut probability to enclosure precision.
* Free uses the weighted prediction without a peak cap. It is a loss reference, not a qualifying constrained decoder.
* One heat restores the [30,723-record table](../shading-floor/Results.md) with its original 245,780-byte layout. This physical replay control has a different partition and peak. Preserve it as a separate comparison.

## Probability and cost

Average uniformly over real initial heat, observations including time zero and all sixteen sites. For a changed coordinate in one record, p is the fraction of interval length on the lower-heat side. Use the midpoint of its rational enclosure after verifying the full enclosure rounds to one probability code per width. Reject unresolved rounding. Require a positive record width, both weights positive and the sum of all record lengths exactly one. Unchanged observations contribute zero. Use the actual p to score all predictions, never the transmitted approximation.

Charge one probability code for each changed (record, forecast, timestamp) triple, including simultaneous changes at different times. Traverse in increasing record, forecast magnitude and timestamp order. Store all codes in one little-endian bit stream with final byte padding. Count the entire payload for all forecasts plus 8,868 bytes, with no variable-width or entropy coding. Verify round trips, padding and bit counts. The order assumes both endpoints replayed across all forecasts to discover changes. Random access would need a separate index or work. Retain two bytes per liquid save and charge no cost for unrelated assets. No finite probability storage claim for Oracle or Free.

## Evaluation

Use squared oriented normal chord and squared absolute roughness error separately. Report RMS after averaging squared loss, never the mean of the branch RMS values. Pool branches with equal weights. Report every peak and RMS per branch and pooled, plus shared payload for finite layouts. For One heat integrate over the merged record and transition cuts on the complete initial heat domain, checking against a separate search on the same partition. Keep zero in peak scoring but assign singleton points zero mass.

Primary question per channel: does any stated finite bit width lower pooled RMS by more than 10⁻¹² relative to Midpoint while keeping peak at or below R + 10⁻¹² and total payload at or below 245,780 bytes? Report the smallest qualifying width and every nonqualifier. Comparisons use unrounded values. A separate question is whether any qualifying width also beats One heat on pooled RMS by more than 10⁻¹². Show the results even if the answer is no. Neither question establishes visibility or practical efficiency.

## Verification

Run test_cap_mean.py, test_probability.py, test_batch_loss.py, test_direct_risk.py, test_regret.py and test_normal_regret.py on invented inputs. Confirm unit lengths, component and raw symbol equivalence with the original two evaluators as in the sampled study. Verify the scalar and spherical weighted solutions independently by endpoint distances. For the Cartesian verifier stop on near-antipodes with sum norm below 10⁻⁸. Use 10⁻¹² absolute tolerance on distances and 10⁻¹⁴ numerical slack in the pointwise squared-loss inequalities. Require feasibility for all capped outputs. Check the expected squared loss inequalities Free ≤ Oracle ≤ each other capped design to numerical tolerance. For a probability perturbation δ the added loss relative to Oracle is at most 2R²|δ| per changed site because the two bounded squared losses differ by at most R². Check this as well. For target distance d also require the [quadratic bound](README.md) c times the excess loss ≤ δ²d², using c = 1 for roughness and c = √(1−d²/4) for normals. This is a pointwise verification, with the same numerical slack. Require maximum and aggregate agreement between evaluators within 10⁻¹². Stop on disagreement and retain failures.

Bound the effect of cut enclosure width on integrated squared losses. Require the sum of enclosure widths across all cuts below 10⁻¹⁵. For a fixed prediction and a single changed coordinate the absolute slope of its expected squared loss in p is at most 4 for a normal or 1 for roughness. For Oracle and Free the minimized objective obeys the same bound by comparison with the minimizing prediction at the other probability. Weight by record lengths so the denominator in p cancels. For One heat moving a reference boundary can affect the squared loss only inside its enclosure. Convert these bounds into RMS intervals before applying decisions. Report unresolved decisions if the sign or threshold depends on the enclosure.

## Reporting details

Report RMS and peak to twelve decimal places. For the mean comparison use true conditional probabilities and the measured endpoint distances. An unknown exact cut can perturb the minimized integrated risk within the stated loss bound. The Oracle and Free peak diagnostics refer to the midpoint of the cut enclosure. These diagnostic peaks do not determine eligibility of the finite designs. For pooling, take the maximum of branch peaks and the square root of the average of branch mean squares. The 245,780-byte ceiling is the original uncompressed single-heat table. Do not substitute results from other storage experiments. Exclude headers, code, random-access directories and per-cell saves from this shared payload. Keep One heat as a separate accuracy reference regardless of its peak.
