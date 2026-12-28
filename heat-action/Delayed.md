# Almost equal initial heats can lead to different frost for hundreds of observations

In the [immediate intervention](Plan.md), the player added heat before any ice formed. We moved the same pulse to minute 30. At −4 °C, two initial heats just 2 × 10⁻¹² mm ice equivalent apart produced **351 different symbols in 541 observations**. With no pulse the same two inputs produced identical symbol sequences. They also agreed if the pulse always cleared the rime.

This result comes from a specific rule in the constructed model. Adding heat clears all rime when the ice fully melts. If any ice survives, the rule retains all rime. A tiny difference in remaining ice can therefore decide whether the entire deposit survives. This is a discontinuity in the assumed response, not evidence about real melting.

## Where to look for the discontinuity

Use the [cooling equations](../forecast-branch/Plan.md) with positive cooling magnitude a, damping b and deposition target D. Time is in hours. Let P = 1/15 mm ice equivalent and τ = 1/2 hour. At the critical initial heat h★ the cell has been frozen for P/a hours just before the pulse. Inverting the liquid duration gives

    h★ = (a/b) [exp(b(τ − P/a)) − 1].

Approaching h★ from either side gives the same limiting post-pulse heat of zero. Approaching from below leaves a rime fraction approaching D[1 − exp(−0.23 P/a)]. Approaching from above clears it. Exactly at h★ the rule clears it too. After another u hours the limiting heat paths both equal −au, while the rime difference decays by a factor exp(−0.23u).

The first symbol difference comes later because the material suppresses weak coverage and frost. Even as the rime difference decays, the growing ice can make its effect on the frost byte larger.

| Air | Critical initial heat | Initial rime gap | First difference (s) | Different observations | Final symbols, cold / warm side |
|---|---:|---:|---:|---:|---|
| −2 °C | 0.190475883256 | 0.018352 | 3140 | 261 | (160,18) / (160,16) |
| −3 °C | 0.261619693483 | 0.019642 | 2830 | 332 | (212,33) / (212,31) |
| −4 °C | 0.332917639599 | 0.016270 | 2710 | 351 | (240,42) / (240,40) |

The table uses one-sided limits. Seconds run from the initial save. Symbols are canonical coverage and frost bytes. We sampled every ten seconds from 1800 through 7200. All three limiting pairs differed at the final observation. Differences need not be consecutive.

Both radii 10⁻⁹ and 10⁻¹² reproduced the limiting counts. At both radii every no-pulse and unconditional-clear control had zero mismatches. This need not hold farther away. At radius 10⁻⁶ unconditional clearing still gave one mismatch at −3 °C, at 6920 seconds.

[Plan](DelayedPlan.md) · [Calculation](delayed.py) · [Full output](delayed.txt). Run `python -B heat-action/delayed.py`. Each row lists intervention, negative decimal exponent of the probe radius or limit, maximum heat and rime separations, mismatch count, first and last mismatched seconds and both final symbols. A dash indicates no mismatch.

The continuous solver and a separate 60-digit calculation agreed on all finite symbols and pulse decisions. The two limit formulas agreed. Both unrounded byte channels stayed at least 0.000059 from the nearest rounding tie in the limit calculations. The symbols are model inputs. We have no image or visibility measurement for this case.

[A fixed-grid lower bound](DelayedGrid.md) shows why even very fine interval storage can lose this distinction.
