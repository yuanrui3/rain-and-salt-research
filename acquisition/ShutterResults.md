# A longer exposure hid part of the frost rounding error

**At the prespecified 120-second exposure, measured error fell by 8.10% with the analytic material and 8.09% with the neural material.** The underlying ice state and the eight-bit encoding stayed fixed. The sensor integrated across two changes in the frost code. Its average came closer to the instantaneous continuous-frost response and moved away from the instantaneous eight-bit response.

[Design published before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/e278610d0a7d92718363ee65392bc9e14deb27a4/acquisition/Shutter.md) · [Integration](finite.py) · [All scores](finite.txt)

![Error against the continuous target falls after the exposure crosses the first frost transition. Error against the eight-bit snapshot rises.](shutter.svg)

## Which target is the camera measuring?

Each entry below is RMS error multiplied by 1,000. Durations are full seconds of exposure. The instantaneous baseline and exposures of 30, 60 and 90 seconds tied because the closest code change occurred 47.93 seconds after the centre.

| Duration | Continuous target, analytic | Continuous target, neural | Byte target, analytic | Byte target, neural |
|---|---:|---:|---:|---:|
| 0–90 s | 0.258566 | 0.258021 | 0 | 0 |
| 120 s | 0.237628 | 0.237140 | 0.020977 | 0.020919 |
| 180 s | 0.022304 | 0.022196 | 0.236723 | 0.236277 |
| 240 s | 0.063645 | 0.063571 | 0.322032 | 0.321417 |

At 120 seconds the one-step AB code changed from 22 to 21 and the four-step BA code from 39 to 38 within the exposure. Six crossings occurred across the full range. The smallest errors against the continuous target were 4.905 × 10⁻⁶ at 188.543 seconds for the analytic material and 4.845 × 10⁻⁶ at 188.519 seconds for the network. The largest errors occurred on the initial plateau. These extrema are descriptive. A low value at one duration does not establish a better way to simulate ice.

## What was held fixed?

We reused one [constructed pair of weather histories](Plan.md). For each schedule we subtracted the image with B first from the image with A first. We then subtracted this response under one update from the response under four. All four lights illuminated the same 16 sites simultaneously. Each material supplied its own instantaneous continuous-frost target. The 64 entries are repeated measurements on this pair.

The camera averaged linear intensity **after** frost was rounded and the material shaded. The exposure was centred 120 seconds after the saved state. We kept the physical predictions fixed. A centred exposure uses information from after its centre, so these results cannot establish real-time forecasting accuracy.

## Verification

Run `python -B acquisition/test_shutter.py`, `python -B acquisition/test_finite.py` and `python -B acquisition/finite.py` from the repository root. The [scalar calculation](finite_check.py) located code transitions by bisection, reconstructed individual light responses and clipped constant segments directly against every reported window. We checked the extrema by scalar minimization on each interval and recovered the earlier simultaneous continuous drift. [All transition times and errors](finite.txt) use half-widths in seconds. The [figure](shutter_figure.py) uses full durations.
