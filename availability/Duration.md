# When the recording clock gives away the answer

The [fixed design](Stopping.md) gives every example the same first 31 observations. The [implementation](stopping.py) passed the prefix, suffix, malformed record and stream checks. One early input remained across 549 invented recordings. There were only 61 distinct completion times.

| Inputs | Distinct inputs | Mean absolute error in seconds | Exact | Largest error in seconds |
|---|---:|---:|---:|---:|
| Early observations with a fixed guess of 70 | 1 | 930/61 | 9/549 | 30 |
| End time, padded mask or normalized time, each separately | 65 | 4/3 | 183/549 | 2 |

An independent calculation explains the [output](stopping.txt). The fixed guess misses by each integer from 1 to 30 twice per sweep, giving 2 × 465 / 61. Each invalid input recovers completion plus the recording tail. Subtracting 60 leaves errors of −2, 0 and 2 seconds in equal numbers. For the 183 recordings with a 60 second tail, all three clocks recover every completion exactly. The fixed guess still succeeds only three times.

A predictor can therefore look accurate without using a single thermal observation. Hold the issue time fixed relative to independently recorded cooling onset. Form the prefix before padding, normalization or selection and test that replacing the suffix changes nothing. This example measures how an input pipeline can leak information. It gives no estimate for actual recordings or model performance.
