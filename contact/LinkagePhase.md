# The wrong join did not transfer

[Plan](LinkagePhasePlan.md) · [All times and controls](linkage-phase.txt) · [Calculation](linkage_phase.py) · [Checks](test_linkage_phase.py)

The [44 misplaced rows](LinkageSwap.md) reversed the comparison on the material used to choose them. **The same mistake reversed neither distinct state on any of the three other materials.** We changed only the phase of the synthetic waves, keeping site locations, film depths, assignment and both fitted methods fixed. The four phase settings had been used in earlier experiments.

![Five of eight material and state combinations admit a reversal before checking codes and none after](linkage-phase.svg)

The entries are table minus neural normal response error, in millionths. Positive favours the neural material. “Best for reversal” allows the wrong assignment to change separately for each phase and time. Each assignment preserves all nine depth histories and moves each site at most one axial step.

| Phase | Second | Registered | Fixed mistake | Best for reversal | After code check |
| --- | ---: | ---: | ---: | ---: | ---: |
| 100 | 3 | −99.384 | +0.299 | +35.984 | −94.569 |
| 100 | 7 | −74.606 | +0.020 | +3.767 | −71.620 |
| 101 | 3 | −52.528 | −62.091 | +58.217 | −43.130 |
| 101 | 7 | −61.870 | −55.001 | +25.623 | −57.960 |
| 102 | 3 | −114.873 | −139.606 | +10.903 | −113.487 |
| 102 | 7 | −116.453 | −137.349 | −24.504 | −115.067 |
| 103 | 3 | −124.706 | −162.167 | −39.615 | −124.431 |
| 103 | 7 | −80.118 | −110.643 | −20.065 | −80.118 |

Eight seconds repeats seven seconds. The last column gives the largest gap among assignments that also pass the [eight-bit neural check](LinkageCode.md). None could reverse the ranking. The check rejected 44, 44, 43 and 42 of the fixed mislinks in phase order. It can protect a comparison without identifying every wrong row.

The first calculation used vectorized reference arithmetic and missed the phase 100 reproduction requirement in the last displayed digits. We restored the original scalar reference calculation for every phase, checked the vectorized values within 1e−12 and recovered the original phase 100 scores at report precision. At 12 and 13 seconds the fixed order had no effect on the gaps. At 14 and 16 seconds both scores were zero.

[Could another fixed assignment reverse two materials at once?](LinkagePhaseJoint.md)
