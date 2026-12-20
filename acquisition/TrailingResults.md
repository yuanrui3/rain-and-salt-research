# The better snapshot was the worse exposure match

A camera that stayed open for 120 seconds gave a closer estimate of the ice response at closing time than one open for 90 seconds. Yet the 90-second camera reproduced its own exposure more faithfully. **The choice of reference reversed the ranking for both materials.** Rounding and temporal averaging partly cancelled each other at 120 seconds.

This [replication design](https://github.com/yuanrui3/rain-and-salt-research/blob/1988412f6864fb16864c6d546d181b89c0a75414/acquisition/Trailing.md) disclosed the preliminary analytic direction before replay. We reused one [synthetic pair](Plan.md) with no new fitting. Unlike the [centred exposures](ShutterResults.md), both windows end at the same instant, 120 seconds after the saved state. The instantaneous control uses that reading alone.

## Two questions about the same reading

We compared the effect of reversing the weather order under four solver updates versus one. Each entry is the difference between those two signed effects. The same 16 sites and four lights contribute to each measurement. The lights sample simultaneously.

* **Closing time** asks how well the average with eight-bit frost estimates the continuous-frost response at the final instant.
* **Matching exposure** compares that same average with continuous frost integrated over precisely the same window. Both cameras average linear intensities after shading.
* **Temporal change** measures how far the continuous average moved from the final continuous response.

The three error columns show RMS × 1,000. The cross term is twice the mean product of the signed matching-exposure and temporal errors × 1,000,000. Adding it to the squares of those two columns recovers the squared closing-time error before rounding.

| Material | Duration (s) | Closing time | Matching exposure | Temporal change | Cross term |
|---|---:|---:|---:|---:|---:|
| Analytic | 0 | 0.25857 | 0.25857 | 0.00000 | 0.0000000 |
| Analytic | 90 | 0.05810 | 0.02900 | 0.03034 | 0.0016136 |
| Analytic | 120 | 0.01040 | 0.05062 | 0.04062 | -0.0041043 |
| Neural | 0 | 0.25802 | 0.25802 | 0.00000 | 0.0000000 |
| Neural | 90 | 0.05794 | 0.02883 | 0.03034 | 0.0016057 |
| Neural | 120 | 0.01038 | 0.05060 | 0.04062 | -0.0041025 |

Analytic · closing time lower · matching exposure higher
Neural · closing time lower · matching exposure higher

Both lines compare 120 seconds with 90 seconds. Neither comparison tied. For the analytic material at 120 seconds, the two component errors each exceeded 0.04 in the table units. Their negative cross term left only 0.01040 at closing time. At 90 seconds the cross term was positive. Scoring only the final instant would reward fortuitous cancellation.

## Scope and checks

This tests a measurement of the **difference between update schedules**, not individual image quality. Each material uses its own continuous response. The two materials share the same history pair and the 64 channels are repeated measurements. The result establishes neither a preferred real camera setting nor performance on unseen storms.

From the repository root run `python -B acquisition/test_trailing.py`, `python -B acquisition/trailing.py` and `python -B acquisition/report_trailing.py`. The [primary calculation](trailing.py) integrates constant byte segments exactly and uses 16-point Gauss–Legendre quadrature for continuous intensities. The [independent check](trailing_check.py) uses scalar shading, bisection and composite Simpson integration with 32 panels. All signed entries agreed within 10⁻¹⁰. The instantaneous control agreed with the centred study. The [table checker](report_trailing.py) reconstructs the displayed values and both rankings from the [archived scores](trailing.txt).
