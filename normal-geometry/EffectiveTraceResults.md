# Which sampled changes survive the material gate?

The [protocol](EffectiveTracePlan.md) uses two hours of known cooling and 721 observations. The walk reached 311 byte pairs and 279 canonical symbols. The gate removed 8,585 boundaries from the [raw comparison](TraceCapacityResults.md).

| Sequence | Records | Minimum bits | 45,247 minus records | 65,536 minus records |
|---|---:|---:|---:|---:|
| Raw | 95,333 | 17 | -50,086 | -29,797 |
| Canonical | 86,748 | 17 | -41,501 | -21,212 |

The canonical sequences do not fit within the reserved liquid range. We compared all 38,781 unordered pairs of representative fields.

| Evaluator | Smallest separation | Pairs at or below 10⁻¹⁰ |
|---|---:|---:|
| First | 1.692718531274e-06 | 0 |
| Second | 1.692718531274e-06 | 0 |

Both evaluators distinguished every representative at the specified threshold.
This is a numerical comparison at 16 registered sites. It does not establish visibility or exact network injectivity. Run `python normal-geometry/effective_trace_score.py`.
