# Could the coarse baseline benefit from the same blending freedom?

**Neither schedule gives the coarse solver a different material output at any registered site.** For each weather order, the early and late predictions agree exactly in the stored roughness and normal components. Every blend of identical endpoints returns that endpoint. Normalizing the stored normals again changed none of the six mean scores at 16 decimal places. The maximum initial length error was 2.23 × 10⁻¹⁶ or less. All [three shared-weight decisions](StormResolution.md) survived this check.

The absence of a material difference has two explanations in these data. Some schedule changes vanish when frost is rounded. Other changes occur only where the reference coverage prevents frost from affecting the material.

| Weather order | Histories | Thickness changed | Continuous frost changed | Frost byte changed | Registered sites with a material change |
|---|---:|---:|---:|---:|---:|
| Wet first | 164 | 15 | 33 | 0 | 0 of 2,624 |
| Dry first | 164 | 22 | 31 | 0 | 0 of 2,624 |

## Moving the rounding threshold

Write the code as floor(255 × frost + u), with the same u for every observation. At the default u = 0.5 all scheduled codes match. Across offsets from zero to one, at least one byte differs over 13.19% of the interval. Yet the neural material differs over only about **3.71 × 10⁻¹³** of the interval. That small width describes exact arithmetic on the recorded binary products. It has no interpretation as a physical probability.

The interval containing the default offset where all codes agree runs from about 0.457596 to 0.518418. For all material values the corresponding interval extends to about 0.526213. An offset just outside one of these intervals can affect a single site or order without changing any others.

## What survives exact arithmetic?

We fixed the recorded initial states and rates and repeated the two updates as rational operations. In all 185 histories with positive reference coverage, the heat after each update is strictly negative in both schedules. Under those conditions the heat increments add. If D is the common deposition target, the rime difference from D is multiplied at each update by max(0, 1 − rate × duration). Swapping the durations changes neither the sum nor the product.

All 51 unequal continuous frost readings at positive coverage became equal under this replay. Of the 143 histories with zero coverage, six retained a frost difference. None of these six could affect the gated material. Thus, under these fixed inputs and gates, exact two-step arithmetic leaves the coarse material invariant for **every** shared offset.

This result depends on the gate and the fixed two-step block. It does not establish invariance of physical states, learned corrections or other weather regimes.

## Reproduction

* [Endpoint audit](CoarseBlendPlan.md) · `python -B coarse_blend.py` · [Scores](coarse-blend.txt)
* [Threshold sweep](CoarseOffsetPlan.md) · `python -B coarse_offset.py` · [Exact interval lengths](coarse-offset.txt)
* [Conditional rational replay](CoarseExactPlan.md) · `python -B coarse_exact.py` · [Counts by coverage](coarse-exact.txt)
