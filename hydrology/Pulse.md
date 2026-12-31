# Why the save should record an irrigation event

In this synthetic example, recording how much water was applied can matter even when the updated soil and groundwater are stored exactly. A small analytical counterexample separates **the effect of an intervention** from the effect of the weather history represented by the same soil stock.

At noon add I mm to soil excess immediately after the [four-reading morning estimate](Clock.md). Save the updated estimates of soil, groundwater and cumulative release. Allow I between 0 and 0.01 mm, small enough for the [linear regime](Plan.md). For the true system apply the same increment at the same time. The forecast still describes one cubic net input over the full day. The final estimate uses the save and readings at 12, 18 and 24 h. The morning reports other than the shared noon reading are no longer available.

Assume cumulative release is carried forward by addition. Specifically the final release estimate has the form

    saved release + F(saved soil, saved groundwater, three afternoon reports).

This excludes a separate action record and the use of cumulative release to decode earlier weather. The increment F may be nonlinear. With 0.01 mm/h observation error, every such rule exceeds the constant-input minimax allowance for final release on at least one of two histories by **more than 0.00000070 mm**. The gap is deliberately small. It establishes a difference in information requirements without asserting any visible or practical loss. See [scope and timing of the questions](PulsePlan.md).

## Constructing identical inputs to the increment

Use z = (t−12)/12, g = z(1−z)(2z−1) and A = z(2z−1). As in the [conservation calculation](Joint.md), write m,d for the three forcing responses to g through noon and midnight, and a,b for the responses to A. Subscripts 1, 2 and 3 index soil, groundwater and release. Define

    λ = a₂/m₂
    p = A − λg
    P = a₁ − λm₁.

The morning groundwater response to p is zero. Its morning soil response P is about 0.485868 hours. At the three afternoon times p takes the values 0, 0 and 1. Throughout the day |p| ≤ 3+6λ < 7.

Let c be the physical release at midnight per mm added to soil at noon. By the [half-day transition](Restart.md),

    c = 1 − exp(−1/4) − (35/33)(exp(−1/70) − exp(−1/4)).

The response to p in final release, after removing the morning release and the contribution from P, is

    K = b₃ − a₃ − λ(d₃ − m₃) − cP.

[Two arithmetic checks](check_pulse.py) give −0.000140620 < K < −0.000140619 hours. A positive rate perturbation at the last report along this direction carries a negative change in the required afternoon release.

Take η = δ = 0.01 mm/h. The table gives net forcing, reported rates and the noon intervention. The constant 1/2 denotes 0.5 mm/h.

| Case | True forcing | Reports | Irrigation |
|---|---|---|---|
| A | 1/2 − η | 1/2 everywhere except 1/2 − δ at midnight | 0 |
| B | 1/2 − δp + η | 1/2 − δp | δP |

The reports satisfy their error limits and both truths are in [0,1] mm/h. In A the morning estimate uses the constant reports. In B the morning estimate uses the four exact samples of the reported cubic, which reduce soil by δP and leave groundwater unchanged. Irrigation restores precisely that soil deficit. The three afternoon reports also coincide. Thus F must return one common value.

## A lower bound without assuming linearity

Write H for the full-day release response to unit constant input. Subtract the **estimated** release saved at noon in each case from the true midnight release in that case. These are the two values F would have to supply for zero final error. Their difference, B minus A, is

    2ηH − δ(b₃ − λd₃) + δcP + δ(a₃ − λm₃)
      = 2ηH − δK.

Any common prediction misses at least one by at least half this distance. Since K is negative, that error exceeds ηH, the usual sharp weather-only bound. The saved release itself can differ between cases. For this reason the result requires additive carryover and does not cover a decoder free to infer inputs from that third field.

## What a separate record buys

In the affine class, the coefficient on saved soil in the release row must equal c to reproduce irrigation exactly. The g constraint then fixes the groundwater coefficient. Exactness on A forces the direct midnight coefficient to equal K. The resulting negative weight alone raises the absolute sample gain above H by at least twice |K|. Conversely, preserving nonnegative effective weights and exactness without irrigation requires the release response to a soil increment to be at most c + K/P, about 0.00134837. This falls short of c by over 0.000289 mm per mm.

With the exact scalar I available separately, subtract it once from saved soil, apply the [conserved downstream continuation](Joint.md), then add the known physical response to I across the three outputs. This restores the sharp report-error bounds in the model and counts irrigation once in the total. An error in the separate record propagates through the difference between the physical and estimator soil columns if the saved stores are fixed. Neither exact timing nor exact amounts can be assumed for a real event. This construction does not handle uncertain timing, runoff or a moisture-dependent change to future forcing.
