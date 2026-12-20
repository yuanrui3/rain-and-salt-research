# A better image average can give a worse estimate of the weather effect

**Only one of 12 new weather pairs reproduced the original reversal for the interaction between weather order and update timing.** For that pair, switching from a 90-second to a 120-second exposure brought the interaction closer to its value at closing time but farther from its continuous average over the same exposure. Pooling errors over the four individual images gave the opposite answer on both targets.

[Design published before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/e443fec1cb89fcb8f61e80b3b794c593798ee436/acquisition/WindowPlan.md) · [All scores](window.txt) · [Original example](TrailingResults.md)

## What changed?

Each pair used the same two hours of weather in both orders. We varied how much of that time went to cold event A and how much to warmer event B. We kept the subsequent 40 minutes of common weather, two update schedules, four lights and 16 surface locations fixed. Both exposures ended 120 seconds after those 40 minutes. We used eight-bit frost for the measurement and continuous frost for the two references, shading before averaging. Each material had its own references.

The **interaction** measures how much the effect of reversing weather order changed when we switched from one update to four. Its error is the RMS of the signed difference of differences over 64 channels. The **pooled** error is RMS over the 256 original entries. It includes errors common to all four images that disappear on subtraction.

![Both materials show one original and two opposite reversals for the interaction, versus two original and five opposite reversals for pooled error.](window.svg)

For both materials the original direction appeared in the interaction at k = 10 and in the pooled images at k = 5 and 6. No pair had it in both. The opposite reversal appeared at k = 2 and 9 for the interaction and k = 7, 10, 12, 13 and 14 for the pooled images. Both errors tied at closing time at k = 3. There were no matching-exposure ties. The two materials agreed on every direction, despite differing numerical errors.

## One pair in detail

At k = 10, A lasted 75 minutes and B lasted 45. The table shows the analytic material, with RMS multiplied by 1,000. This example illustrates the observed reversal. It is part of the count above.

| Reference | Interaction, 90 s | Interaction, 120 s | Pooled, 90 s | Pooled, 120 s |
|---|---:|---:|---:|---:|
| Closing instant | 0.11468 | 0.10917 | 0.23248 | 0.26917 |
| Matching exposure | 0.15541 | 0.16288 | 0.08958 | 0.05614 |

The interaction contributes its squared RMS divided by 16 to the pooled mean square. The remaining contributions are the squared effects of the mean, weather order and schedule, each computed from a signed row sum divided by four. Their changes can outweigh a change in the interaction. In the second row the pooled error dropped even as the interaction error rose.

## Counts for the full grid

Lower and higher compare the 120-second error with the 90-second error. Absolute differences at most 10⁻¹⁰ count as ties before display scaling. Each three-row block covers all 12 pairs. The last table counts the original direction only.

| Material | Error | Closing time | Matching lower | Matching tied | Matching higher |
|---|---|---|---:|---:|---:|
| Analytic | interaction | lower | 4 | 0 | 1 |
| Analytic | interaction | tie | 0 | 0 | 1 |
| Analytic | interaction | higher | 2 | 0 | 4 |
| Analytic | pooled | lower | 1 | 0 | 2 |
| Analytic | pooled | tie | 1 | 0 | 0 |
| Analytic | pooled | higher | 5 | 0 | 3 |
| Neural | interaction | lower | 4 | 0 | 1 |
| Neural | interaction | tie | 0 | 0 | 1 |
| Neural | interaction | higher | 2 | 0 | 4 |
| Neural | pooled | lower | 1 | 0 | 2 |
| Neural | pooled | tie | 1 | 0 | 0 |
| Neural | pooled | higher | 5 | 0 | 3 |

| Material | Both | Interaction only | Pooled only | Neither |
|---|---:|---:|---:|---:|
| Analytic | 0 | 1 | 2 | 9 |
| Neural | 0 | 1 | 2 | 9 |

These are deterministic sensitivity checks within one synthetic family. The equal-duration example served only as a software control. The two materials share all 12 pairs. The counts neither estimate frequency in natural weather nor establish which exposure looks better.

## Reproduction and archive

From the repository root run the following with assertions enabled.

```sh
python -B acquisition/test_window_scores.py
python -B acquisition/test_window_check.py
python -B acquisition/test_window_report.py
python -B acquisition/window_grid.py
python -B acquisition/window_report.py
python -B acquisition/window_figure.py
```

The [grid calculation](window_grid.py) and [scalar check](window_check.py) agreed on integrated fields and both RMS errors within 10⁻¹⁰, and on all rankings. Analytic threshold times agreed with bisection within 10⁻⁷ seconds. Both the instantaneous and equal-duration controls passed. The energy decomposition passed to absolute tolerance 10⁻¹⁴ in mean square. All scheduled pairs were retained.

Each numeric row of [the archive](window.txt) lists material, k, exposure seconds, reference, interaction RMS, pooled RMS and mean-square contributions in order of mean, weather order, update schedule and interaction. A lasts 450k seconds and B lasts the remainder of 7,200 seconds. Duration zero is the instantaneous control. The four entries after `directions` compare closing time then matching exposure for the interaction, followed by the same two for pooled images. Count rows follow the tables above in row order. The [table checker](window_report.py) recomputes directions and totals from the stored measurements. The [figure](window_figure.py) displays the same counts.
