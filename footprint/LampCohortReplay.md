# What survives a change of numerical implementation?

[Design](LampCohortReplayPlan.md) · [Endpoint differences](lamp-cohort-inputs.txt) · [Exporter](lamp_cohort_export.py) · [Checks](test_lamp_cohort_replay.py) · [Bounds](lamp-cohort-replay.txt)

The [exact threshold](LampCohortExact.md) depends on the last digits of the lamp responses. The wider [bracket](LampCohortRadius.md) survives bounded changes in those responses.

If each signed lamp difference changes by at most ε, the intensity contrast at each site changes by at most ε. The weights are nonnegative and sum to one, and taking absolute values cannot increase this bound. A mean changes by at most ε. Subtracting two means therefore changes either decision margin by at most 2ε, provided the coverage sets stay fixed.

| Maximum change allowed per signed difference | Lower endpoint still certified | Upper endpoint still has a failure witness |
| --- | --- | --- |
| 10⁻¹³ | Yes | Yes |
| 10⁻¹² | Inconclusive | Inconclusive |

The original vector calculation reproduced all saved differences exactly on the collection machine. The independently evaluated scalar lighting differed by at most 1.03 × 10⁻¹⁴. Both pass the stricter check. Inconclusive means the bound alone cannot settle that endpoint. We did not test a second device.

## Replaying the calculation

The 13,065 archive rows give the phase, time in seconds, zero-based site ID and twelve signed intensity differences in units of 2⁻⁶⁰. Positive means the wash-first order was brighter. Within each phase the 41 contributing rows at 11 seconds precede the 24 at 12 seconds. Shared sites with equal film contribute exactly zero. All 110 and 56 shared sites remain in the respective denominators.

The [input reader](lamp_cohort_fixture.py) verifies a fixed checksum, row identities and exact binary representation. The exact vertex calculations use those data. The original material and lighting checks still evaluate the model directly, including an independent replay of the signed differences. The [perturbation calculation](lamp_cohort_replay.py) compares the same two endpoints against the maximum tolerable error. None of these bounds accounts for an error in site identities or coverage.
