# Selected reversals and shuffled surfaces tell different stories

[Plan](CoupledAuditUniformPlan.md) · [Counts](coupled-audit-uniform.txt) · [Calculation](coupled_audit_uniform.py) · [Exact sign checks](test_coupled_audit_uniform.py)

**None of 32,768 balanced shuffles reversed both comparisons** under either uniform numerical reference. The [joint example](CoupledAuditJoint.md) chose surfaces and reference switches deliberately. Here each of the 128 ordinary synthetic nights receives one of four surface labels at random, with 32 nights per label. Every night uses the same reference step. Both shaders see the same draws.

| Reference | Analytic mean ± SD | Neural mean ± SD | Correlation | Analytic reversals | Neural reversals |
|---|---:|---:|---:|---:|---:|
| 2 s | −0.008402 ± 0.000096 | −0.008594 ± 0.000097 | 0.9876 | 0 | 0 |
| 10 s | −0.000305 ± 0.000090 | −0.000524 ± 0.000092 | 0.9853 | 12 | 0 |

The means, standard deviations and correlations follow from the [balanced assignment law](CoupledAuditBalance.md). Counts are finite draws. Positive scores mean streaming has greater absolute error than coarse physics in predicting the change in roughness under idling compared with parking. No draws tied. With ten-second references the analytic mean is closer to zero, so closely correlated scores can still cross zero at different rates.

The [balanced maxima](CoupledAuditQuota.md) exclude either reversal at two seconds. Each individual reversal is possible at ten seconds. Zero observed joint reversals cannot establish impossibility. Reusing these nights measures sensitivity to a surface assignment rule and adds no independent evidence about weather.

[Shared assignments that reverse both comparisons](CoupledAuditCommon.md)
