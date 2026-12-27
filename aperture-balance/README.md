# The effect of weighting opposite rays equally

[Results and chart](Results.md) · [All bounds and decisions](results.txt) · [Reproduce the analysis](Results.md#verification)

The [earlier check](../receiver/Results.md) allowed two recorded views to use different points near the detector rim. What if light from opposite points contributes equally? The [design](Plan.md) also considers intermediate cases by limiting the mass that can remain after matching opposite weights.

For example, a detector with 75% of its sensitivity at one point and 25% at the opposite point has half its mass in a balanced pair. The unmatched half is free. Its total variation distance from its reflection is 1/2. A detector with all its weight on the central ray has distance zero.

A [separate sensitivity check](Gain.md) asks whether one pair of view corrections could allow all three specimens to fit.

Run the probability checks from the repository root.

```sh
python -B aperture-balance/test_symmetry.py
```

This [finite test](test_symmetry.py) enumerates 495 probability allocations and checks 60 extrema. It uses no measured intensities. These are sensitivity cases, and the actual instrument weights remain unknown.
