# The sites disagreed on 85 nights, but the effect on uncertainty was small

If a windshield remembers the wrong weather order, all 64 sampled points must live with the same mistake. On **85 of 512 synthetic nights**, the pattern of mistakes that maximized normal error at one site minimized it at another. Treating every site as free to pick its own pairing widened the range of mean errors. Enforcing a common history removed only **0.00374%** of that range. For roughness the two ranges were identical.

This two-second replay was the [primary comparison](https://github.com/yuanrui3/rain-and-salt-research/blob/7860cbcfb73d45c75b1219a309a2b0c2e71a71f6/flag-reliability/Spatial.md). We knew the [earlier forecast errors](Results.md) before designing this retrospective check. Each night represents two weather orders and two actions, parked or idling with defrost. We measured the difference between the two action responses at each registered location. We used absolute error for frost and roughness and Euclidean distance for the change in the normal vector.

## Which mistakes can happen together?

The two flags, one per history, each have probability p of being wrong. We vary how often both are wrong together while keeping that probability fixed. Three choices of what must stay together give three widths, each the largest mean loss minus the smallest.

* **A** uses the same pairing probabilities on every night.
* **B** lets the pairing depend on the night, with one common choice across the surface.
* **D** lets it depend on the site as well. This gives a bound because a single flag cannot disagree with itself across the windshield.

In the table the three widths use p = 0.1. The extra column gives the difference D − B per unit p, and the share is that difference divided by D. Both ratios are independent of p for 0 < p ≤ 0.5. The [full report](spatial.txt) gives the coefficients, widths and results with a second solver.

| Step (s) | Signal | Positive | Negative | Zero | Mixed nights | Mixed at tolerance | Width A | Width B | Width D | Extra per unit p | Share |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | frost | 166 | 0 | 346 | 0 | 0 | 0.01171151 | 0.01171151 | 0.01171151 | 0 | 0% |
| 2 | roughness | 10470 | 0 | 22298 | 0 | 0 | 0.005570298 | 0.005570298 | 0.005570298 | 0 | 0% |
| 2 | normal | 31538 | 910 | 320 | 85 | 85 | 0.0006579767 | 0.0006579837 | 0.0006580083 | 2.45776e-07 | 0.0037352% |
| 10 | frost | 155 | 0 | 357 | 0 | 0 | 0.01197742 | 0.01197742 | 0.01197742 | 0 | 0% |
| 10 | roughness | 9980 | 0 | 22788 | 0 | 0 | 0.005681243 | 0.005681243 | 0.005681243 | 0 | 0% |
| 10 | normal | 31596 | 852 | 320 | 87 | 87 | 0.000666492 | 0.0006664957 | 0.0006665148 | 1.90514e-07 | 0.0028584% |

Positive sites incur more expected error when both flags are wrong together than when mistakes are mutually exclusive. Negative sites favour the opposite pairing. A zero means the expectation is unchanged. Counts cover 512 × 64 night-site combinations per material and one scalar per night for frost. A mixed night includes at least one site of each strict sign. The tolerance treats magnitudes up to 10⁻¹⁰ as zero.

At two seconds the normal width increased by about 2.46 × 10⁻⁸ at 10% flag error. At ten seconds it increased by about 1.91 × 10⁻⁸, with 87 mixed nights. The counts alone give no measure of the increase. For each night the increase per unit probability is twice the smaller of the positive and negative contributions, each averaged over the entire surface. Many opposite signs can therefore coexist with very little widening.

## Why the normal channel needs a separate check

For each scalar, reversing a flag moves the predicted action response from one endpoint of an interval to the other. The paired error coefficient is zero for disjoint intervals of response errors and otherwise has magnitude twice their overlap. A vector has no single ordering. In an invented two-dimensional example, take the initial interaction error (−2, −2) and the two response changes (−2, −2) and (−1, 2). Their dot product is negative. The mixed difference of squared distances is positive, yet the mixed difference of distances is √8 + √45 − √32 − √17, which is negative. Swapping the loss would change the conclusion.

The [integer checks](spatial.py) use exact binary endpoint values before any subtraction. We checked each nonzero sign with independent integer square-root bounds. No sign was unresolved. The [replay](surface.py) recovered the earlier aggregate results, the two shared widths from their slopes and the mixed differences by direct substitution into all four scenarios. The alternate fit and the 10⁻¹⁰ sensitivity check both preserved every reported sign count and the strict comparison. The widths are numerical summaries. The exact sign claims apply to the computed endpoints. No measured metadata error rate, visibility threshold or field validation follows.

From the repository root after the preceding [forecast checks](Results.md#verification), run

```sh
python -B flag-reliability/test_spatial.py
python -B flag-reliability/test_surface.py
python -B flag-reliability/surface.py
python -B flag-reliability/check_surface.py
```

Compare the third output with [spatial.txt](spatial.txt). The final command verifies the table, slope agreement and the relations between the reported widths.
