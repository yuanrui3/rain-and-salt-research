# A flat sample can pass as a tilted one

All four lights would give intensity 32 at time zero. The surface stays flat as brightness increases by one unit per tick. Fire the lights in order 0, 2, 3, 1 at ticks −7, −5, −3, −1. Sorted by light index the responses are 25, 31, 27, 29. Both opposing pairs sum to 56. A simultaneous [diffuse fit](Opposed.md) explains the data exactly with slopes 1/7 and 1/21. **The fit passes and the tilt is entirely spurious.**

[Design](Timing.md) · [Estimator](timing.py) · [Independent checks](test_timing.py) · [Results](timing.txt)

## What a second sweep buys

For one sweep we permuted the four lights. For two sweeps the first order was fixed and we permuted the second over ticks 1, 3, 5, 7. Each row covers 24 orders. Exact recovery requires all four target intensities.

| Method | Inconsistent | Feasible tilt | Flat | Exact |
|---|---:|---:|---:|---:|
| Single sweep treated as simultaneous | 16 | 8 | 0 | 0 |
| Mean of each light's two readings | 20 | 3 | 1 | 1 |
| Interpolation at zero | 0 | 0 | 24 | 24 |

For measurements centred a ticks before and b ticks after the target, weight them by b/(a+b) and a/(a+b). This cancels a separate linear trend for each light. The unweighted mean does so only for symmetric times or a constant signal.

## Exposure and curvature

Suppose a light's response has absolute second derivative at most M throughout both exposure windows and the intervening time. Let u and v be the shutter durations and w = b/(a+b). The absolute error is bounded by

    (M/2) [ab + (w u² + (1−w) v²)/12].

The combined sampling distribution has mean at the target. Its second moment about that target is the bracketed expression because a uniform shutter of width u has variance u²/12. Taylor's remainder gives the bound. A quadratic with second derivative M or −M attains it. Direct integration and a separate three-point quadrature check agree, including for unequal widths. This does not require identical trends across lights.

With M = 1 the **repeated order** uniquely minimized both the largest bound and their sum. Reversing the order makes simple averaging valid for linear drift, but pairs the earliest reading with the latest. The most distant light then gets much more curvature uncertainty.

| Duration | Second order | Largest bound | Sum |
|---|---|---:|---:|
| 0 | Repeated | 15/2 | 22 |
| 0 | Reversed | 49/2 | 42 |
| 2 | Repeated | 23/3 | 68/3 |
| 2 | Reversed | 74/3 | 128/3 |

Six orders tied at the worst maximum at each duration. Reversal alone gave the largest sum. These comparisons use equal curvature budgets and exact centres. They say nothing about the actual drift of any archived material.

Run `python contact/test_timing.py`. Timestamps, linear sensor response, synchronization, exposure weighting and a defensible smoothness limit need independent validation. Sudden coverage changes can violate smoothness. Repeated observations of an excluded light belong only to the target. A [separate design](Prediction.md) tests prediction from the other three lights.
