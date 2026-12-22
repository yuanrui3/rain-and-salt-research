# The order advantage depends on how projection directions vary

**The primary test failed for both materials.** On the 121 two-second collisions, choosing one axis per surface preserved the advantage of storing the weather order. Allowing a separate axis at each registered site reversed it. Of 256 sites, 25 admitted a negative direction with analytic predictions and 224 with neural predictions. Each axis stays fixed across nights and actions.

The table reports minimum gains in mean squared projected normal-response error. A negative gain favours the frost-only forecast. The three minima allow one axis per site, per surface or for the whole group. Counts give nights on each of four surfaces. Negative counts sites with minima below −10⁻¹². Degrees give a sufficient open radius around a common axis, rounded down. They do not estimate the angle needed to cause a reversal.

| Seconds | Material | Nights | Counts | Site | Surface | Common | Negative | Degrees | Site test |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| 2 | reference | 121 | 26/27/33/35 | -3.8046e-10 | 7.3078e-07 | 8.2231e-07 | 25 | 0.226 | reversal |
| 2 | reference | 391 | 102/101/95/93 | within tolerance | 1.0844e-06 | 1.1892e-06 | 0 | 0.131 | unresolved |
| 2 | reference | 512 | 128/128/128/128 | within tolerance | 1.0038e-06 | 1.1042e-06 | 0 | 0.142 | unresolved |
| 2 | neural | 121 | 26/27/33/35 | -7.5859e-08 | 7.2270e-07 | 8.0999e-07 | 224 | 0.223 | reversal |
| 2 | neural | 391 | 102/101/95/93 | -7.6580e-08 | 1.0673e-06 | 1.1670e-06 | 233 | 0.129 | reversal |
| 2 | neural | 512 | 128/128/128/128 | -6.9818e-08 | 9.8872e-07 | 1.0844e-06 | 226 | 0.14 | reversal |
| 10 | reference | 121 | 26/27/33/35 | -4.5123e-10 | 8.2983e-07 | 9.2729e-07 | 22 | 0.206 | reversal |
| 10 | reference | 391 | 102/101/95/93 | within tolerance | 1.0589e-06 | 1.1605e-06 | 0 | 0.13 | unresolved |
| 10 | reference | 512 | 128/128/128/128 | within tolerance | 1.0073e-06 | 1.1068e-06 | 0 | 0.141 | unresolved |
| 10 | neural | 121 | 26/27/33/35 | -8.2502e-08 | 8.2109e-07 | 9.1423e-07 | 226 | 0.203 | reversal |
| 10 | neural | 391 | 102/101/95/93 | -7.4765e-08 | 1.0415e-06 | 1.1379e-06 | 241 | 0.128 | reversal |
| 10 | neural | 512 | 128/128/128/128 | -6.9087e-08 | 9.9174e-07 | 1.0865e-06 | 232 | 0.139 | reversal |

Why do some analytic minima nearly vanish? At a fixed site, the [analytic slope](../materials/ice.py) scales one fixed two-dimensional vector. Normalization keeps the normal in the plane spanned by that vector and the vertical. A horizontal axis perpendicular to the slope gives zero projected error for either analytic prediction. Consequently the analytic site minimum cannot be strictly positive in exact arithmetic. This explanation follows inspection of the results.

Component clipping could break this argument. Here the slope multiplier is at most 1.38. Multiplying that bound by the sum of absolute wave coefficients weighted by the absolute direction components bounds the horizontal components by 1.132 and 1.064, both below the clipping threshold of 1.5. A [separate audit](audit_site.py) verifies perpendicularity at the simulated and fitted endpoints. It also recovers all 12 negative-site counts using shifted leading principal minors instead of eigenvalues.

The [protocol](SitePlan.md) allows discontinuous axes selected from the same synthetic training pairs. These extrema do not show a visible reversal under real lighting. The [scorer](site_score.py) checks minimizing projections directly and reconstructs the [common spectra](directional.txt). The [archive](site.txt) includes spectral ranges.
