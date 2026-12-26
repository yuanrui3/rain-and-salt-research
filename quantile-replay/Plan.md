# Recovering the finite display weights by replay

Freeze this comparison before any probe evaluation on the synthetic pond. Preserve the earlier [stored-stream experiment](../return-risk/Plan.md) and its byte charges and decisions unchanged. The new comparison asks whether a different decoder can reproduce every finite code on demand and quantifies its extra queries.

## Frozen inputs

Use all 2,218 records on the same 32-bit heat grid, zero initial rime, all 721 observations including zero, the same canonical material symbols and the fixed forecasts −2, −3 and −4 °C. Test 1, 4 and 8 bits separately, including widths that exceed the original storage limit or fail an accuracy test. Use the declared order and nearest-grid rule with ties upward. Keep the original rational cut enclosures and byte stream strictly on the reference side of the comparison. Require that the stored-stream experiment has passed its own verification. A failed reference leaves this comparison pending.

## Procedure

For each record and forecast query the two endpoint histories. Identify changed observation indices by comparing the symbols. Recover counts with [binary search](README.md) from rationally placed interior probes. The decoder receives the endpoints of the saved heat interval, the bit width, and a function returning symbols at requested times and heat. It receives no cut values, counts, event indices, precomputed histories, target heat or probability codes. For the callback evaluate the continuous cooling formula and byte rounding directly, then map to canonical symbols. Reuse the two endpoints across widths but charge each width its own pair per record and forecast. Do not credit caching across adjacent records.

Independently check every probe against the certified history by searching ordered transitions with rational comparisons. Require strict separation from both ends of each enclosing bracket at each queried heat. If any bracket contains a queried heat, mark that width unresolved and retain the first witness. Do not break ambiguity by reading the expected bit. Reject any endpoint mismatch, third queried symbol, disagreement between evaluators, missing or extra changed coordinate, code discrepancy or byte mismatch. Retain the first failure in forecast, record and query order. A failure for one width does not remove the other widths.

## Accounting and decisions

For each width and forecast report changed coordinates, individual interior symbol queries, distinct interior heats summed across records, maximum interior heats for a record and the first record reaching it. Pool counts by addition and maxima by first occurrence in forecast order. Check the query totals independently from the occupied prefixes of the reference codes. Compare with requesting all S = 2ᵇ − 1 interior heats for each record having a change. Count the two endpoints separately. Require exact packed-byte equality in the original record, forecast, time order including zero padding. A successful width recovers all its finite weights using the existing 8,868 shared boundary bytes and two bytes per liquid save. Report the omitted weight payload separately. No savings are claimed for code, working memory or runtime.

Run test_search_weights.py on invented inputs before any pond comparison. Include exact midpoint ties and an invisible double change as negative controls. Agreement implies identical inputs to the frozen deterministic predictor. It does not establish accuracy outside the original observation grid, a unique physical state, perceptual equivalence or practical speed.
