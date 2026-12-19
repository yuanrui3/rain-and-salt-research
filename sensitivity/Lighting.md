# Does the benefit of remembering frost survive shading?

**Adding a four-bit arrival reading reduced error in the shaded response to defrost by 31.3–34.4% across all twelve comparisons.** This is the error in how much the effect of idling with automatic defrost changes when we reverse the weather history. The comparison already gives both forecasts the same weather information and the order flag.

[Design fixed before shading](Transfer.md) · [Probe calculation](transfer.py) · [Every score](transfer.txt) · [Earlier state forecasts](../chronology/README.md)

## From weather to light

At 180 seconds after arrival, subtract the parked intensity from the idling intensity. Subtract that response under cold-first weather from the corresponding response under wet-first weather. We calculate the signed interaction at each of 64 fixed sites before taking absolute errors. We average within nights first. The reference is analytic shading at that replay's own simulated states.

Eight lights share a vertical plane with the view. Four more lie outside that plane. The two groups differ in elevation and sample count as well as azimuth. We evaluate both groups separately. The [synthetic lighting rule](Transfer.md) maps roughness to a highlight exponent. No directional signal entered the earlier fits. No light or half-vector dot product required clipping.

| Replay | Lights | Analytic | Table | Neural |
|---|---|---:|---:|---:|
| 2 s | In plane | 31.78% | 31.77% | 31.76% |
| 2 s | Outside | 34.40% | 34.39% | 34.39% |
| 10 s | In plane | 31.34% | 31.34% | 31.32% |
| 10 s | Outside | 33.77% | 33.76% | 33.75% |

Each percentage is the relative reduction in mean absolute interaction error from WeatherFlag to Combined. Absolute endpoint errors also fell in every comparison, by 26.9–30.2%. The same 512 synthetic training nights underlie all cells. Each night was excluded from its own regression fit. There are no new storm families here.

## A small reversal in the material comparison

The table produced smaller interaction errors than the network with exact states under both lighting groups. With forecast states the table retained that advantage in the plane, while the network had slightly smaller interaction errors under the four other lights. This reversal appeared with both forecasts at both steps. The table retained lower endpoint error throughout.

| Two-second replay, lights outside the plane | Table interaction error | Neural interaction error | Neural minus table |
|---|---:|---:|---:|
| Exact states | 0.00041116 | 0.00073879 | +0.00032763 |
| Weather and order | 0.07760473 | 0.07759355 | −0.00001118 |
| Weather, order and four frost bits | 0.05091633 | 0.05091161 | −0.00000472 |

For scale, predicting zero interaction here gives 0.17711226 error. The tiny nominal neural advantage with forecasts cannot establish better material estimation. A model with larger endpoint errors can preserve a particular difference more accurately. These comparisons reuse four fixed synthetic surface patterns and one view. They provide no evidence that a player could see the differences.

## Does one light change the ranking?

**Yes. All four apparent neural wins outside the plane reversed when we omitted the first of those four lights.** That direction is 18° from the surface normal at 90° azimuth. The [omission plan](Robustness.md) was fixed after the aggregate results were known. We changed no fits. Each omission removes one direction or all 128 nights assigned to one of four surface patterns. The latter changes both the pattern and the nights, so it cannot identify a surface effect in isolation.

Each entry below counts **single omissions that reversed the original mean ranking**. The first number counts omitted phases out of four, the second omitted lights out of eight in the plane or four outside it. There were no ties after omission.

| State | Lighting group | Lower error with all data | 2 s phase / light | 10 s phase / light |
|---|---|---|---:|---:|
| Exact | In plane | Table | 0 / 0 | 0 / 0 |
| Exact | Outside | Table | 0 / 0 | 0 / 0 |
| Weather and order | In plane | Table | 2 / 1 | 2 / 1 |
| Weather and order | Outside | Neural | 1 / 1 | 1 / 1 |
| Also four frost bits | In plane | Table | 1 / 0 | 1 / 0 |
| Also four frost bits | Outside | Neural | 2 / 1 | 2 / 1 |

The exact-state advantage for the table survived every omission. None of the eight forecast rankings did. With four frost bits outside the plane at two seconds, for example, the network had lower error on 250 nights, tied on four and had higher error on 258 despite its lower overall mean. These counts do not establish a preference on new nights.

Run `python sensitivity/omit.py` for the [paired report](omit.txt). Negative values favor the network. The report includes night medians, lower, tied and higher counts, individual phase and direction means, retained means in the same order, and their ranges. Direction order follows the [fourth camera fixture](../drying/test_screen.py), with the first eight directions in plane. Phase order follows night identifier modulo four. The script checks scalar four-branch sums and verifies each retained mean by direct removal and subtraction.

## Verification

Run `python sensitivity/transfer.py` from the repository root. The script reproduces the earlier state and material interaction scores. An alternate calculation uses explicit half angles at the first and last site of every night and branch. A signed four-term sum checks the nested differences. The exact-state analytic control has zero error and a repeated order has zero interaction.
