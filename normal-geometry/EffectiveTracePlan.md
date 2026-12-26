# How many byte trace changes survive the material gate?

The [raw trace count](TraceCapacityResults.md) includes changes to decoder inputs even when the output cannot change. Reuse its complete continuous-heat domain, fixed cold block and 721 observations. Test the same frozen neural material with byte frost, predicted coverage and 16 registered sites. Freeze before evaluating the gate on these cuts or comparing the reachable fields. This is a follow-up on inspected input counts. No new weather pairs or training.

## Fixed equivalence

For coverage byte j and frost byte f use the [existing support](StateReplayPlan.md). When j ≤ 10 or f = 0, the gate product vanishes. Assign that pair the symbol (0,0). Otherwise assign (min(j,240),f). All j ≥ 240 yield unit support. In the decoder only f enters the learned features and the support enters through its product with f. Therefore identical symbols imply identical fields in exact arithmetic. This rule is fixed without inspecting the neural outputs.

As initial heat increases, both raw bytes at each timestamp are nonincreasing. The symbol map preserves this partial order. Count distinct symbol sequences by walking the [certified cuts](TraceCapacityPlan.md) in order and counting boundaries that change any symbol at any sampled time. A change cannot be reversed. Include the initial sequence. Report raw and effective counts, removed cuts, minimum fixed bit width, and surplus or shortfall against 45,247 and 65,536 records. Primary question is whether the symbol sequences fit the liquid reservation. This result concerns the defined equivalence, which might distinguish more states than the decoder.

## Registered outputs

Collect every distinct raw pair reached at any time in the walk, including both endpoints. Evaluate them in both published material implementations. Require finite fields, unit normal lengths and agreement within 10⁻¹² per component. Require identical symbols to produce the same fields within that tolerance. For every unordered pair of distinct symbols compare their representative outputs using the maximum across sites of the larger of chord length and absolute roughness change. Take the lexicographically first raw pair per symbol. Report numbers of raw pairs and symbols, minimum separation and how many symbol pairs have distance at most 10⁻¹⁰ in each implementation. Compare the full classifications across implementations. Treat any distance within 10⁻¹² of the threshold as unresolved. If any pair fails to separate, withhold the inference from symbol counts to numerical field counts. Do not cluster by nontransitive tolerances. This cannot establish perceptual visibility or exact real-arithmetic injectivity of the network.

## Audit

Reconstruct each timestamp's raw and symbol sequence independently using bounded batches of direct packing at the interior representatives from the trace audit. Compare every boundary flag with the walk, compare reached raw sets, check endpoint consistency, and recover the published joint count. Cross-check all 65,536 byte pairs against the support formula and the zero-product rule. Use no new fit or tuning. Stop on unexplained mismatch. Test invented monotone sequences including both plateaus, simultaneous changes and changes at distinct times first with `python normal-geometry/test_effective_trace.py`.
