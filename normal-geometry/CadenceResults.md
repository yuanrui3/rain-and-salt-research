# Exact records when only selected observations must survive

The [protocol](CadencePlan.md) retains both endpoints and one phase of each stride. Phase is a zero-based offset in ten-second units. The decoder knows the phase. The last column counts how many phases individually fit 45,247 liquid records.

| Trace | Seconds | Phases | Min | First min phase | Max | First max phase | Fit |
|---|---:|---:|---:|---:|---:|---:|---:|
| Raw | 10 | 1 | 95,333 | 0 | 95,333 | 0 | 0 |
| Raw | 20 | 2 | 47,717 | 0 | 47,842 | 1 | 0 |
| Raw | 30 | 3 | 31,855 | 0 | 32,004 | 2 | 3 |
| Raw | 60 | 6 | 15,980 | 0 | 16,172 | 5 | 6 |
| Raw | 120 | 12 | 8,048 | 0 | 8,260 | 11 | 12 |
| Raw | 300 | 30 | 3,283 | 0 | 3,503 | 29 | 30 |
| Raw | 600 | 60 | 1,697 | 0 | 1,921 | 59 | 60 |
| Raw | 1200 | 120 | 904 | 0 | 1,128 | 118 | 120 |
| Raw | 3600 | 360 | 363 | 0 | 589 | 357 | 360 |
| Raw | 7200 | 720 | 226 | 0 | 472 | 613 | 720 |
| Canonical | 10 | 1 | 86,748 | 0 | 86,748 | 0 | 0 |
| Canonical | 20 | 2 | 43,420 | 0 | 43,539 | 1 | 2 |
| Canonical | 30 | 3 | 28,989 | 0 | 29,128 | 2 | 3 |
| Canonical | 60 | 6 | 14,545 | 0 | 14,725 | 5 | 6 |
| Canonical | 120 | 12 | 7,328 | 0 | 7,524 | 11 | 12 |
| Canonical | 300 | 30 | 2,990 | 0 | 3,195 | 29 | 30 |
| Canonical | 600 | 60 | 1,545 | 0 | 1,753 | 59 | 60 |
| Canonical | 1200 | 120 | 822 | 0 | 1,031 | 118 | 120 |
| Canonical | 3600 | 360 | 331 | 0 | 542 | 357 | 360 |
| Canonical | 7200 | 720 | 211 | 0 | 457 | 613 | 720 |

Canonical sequences first fit for every phase separately at 20 seconds.
Raw sequences first fit for every phase separately at 30 seconds.

If phase is chosen after saving, the union recovers the full schedule. One record that must answer every phase still requires 95,333 raw or 86,748 canonical choices. The continuous dynamics are unchanged. This does not test interpolation, visibility or frame rate. Run `python normal-geometry/cadence_score.py`.
