# An exposure chosen for local sensitivity reversed a weather comparison

In the [small frost fixture](ClipSweep.md), a 15° ring at gain 64 maximized the weakest local response and never clipped a reading. On the [164 previously examined weather pairs](PatchDrift.md), the same setting clipped 15,500 of 83,968 target readings. It also **reversed which training penalty gave the smaller error in the effect of weather order**.

## What changed at 15°

Errors below are RMS in millionths of the original signal. Each predictor and its analytic reference passed through the same readout. The wet-first minus dry-first contrast was formed afterward.

| Readout | Training weight | Contrast drift | Contrast error | Endpoint error |
|---|---|---:|---:|---:|
| Linear | Higher | 232.04 | 329.46 | 552.37 |
| Linear | Lower | 192.74 | 333.16 | 532.28 |
| Linear | Coarse solver | 0 | 262.14 | 466.49 |
| Gain 64 with ceiling | Higher | 103.28 | 195.35 | 198.79 |
| Gain 64 with ceiling | Lower | 92.86 | 183.59 | 190.73 |
| Gain 64 with ceiling | Coarse solver | 0 | 134.75 | 126.04 |

Higher weight reduced contrast error by about 3.70 millionths before clipping and increased it by 11.77 millionths afterward. It had larger drift and larger endpoint error in both readouts. The coarse solver had the smallest errors in both. No predictions or physical histories were changed.

For gain g the readout is min(1, g S)/g. For a single endpoint, imposing the same ceiling on prediction and target cannot increase their absolute difference. But the errors in two histories can cancel differently once one history saturates. A smaller clipped error does not establish greater accuracy in the original signal.

## All six gains and four rings

Within each ring we compared the sign of higher minus lower RMS error before and after clipping. Among 24 settings the only strict reversal was the contrast error at 15° and gain 64. At 5° and gain 64 every reading saturated, giving a tie at zero for all three metrics. The remaining 22 settings preserved all three rankings. This is a census of related settings from the same inputs.

At 15° and gain 64, the higher and lower penalties saturated 15,589 and 15,590 predicted endpoints respectively. Of 20,992 pair, site and lamp combinations, 2,158 and 1,791 respectively went from nonzero drift to zero within 10⁻¹⁰. None crossed the other way. Zero drift in the clipped signal cannot establish physical persistence.

[Plan](ClipTransferPlan.md) · [Code](clip_transfer.py) · [All results](clip-transfer.txt). Run `python -B penalties/clip_transfer.py`. Rows give ring, gain, method, three RMS values in table order without the millionfold scale, saturated predictions and targets, and counts entering and leaving the zero band. Each ring uses 164 pairs, 16 sites and eight lamps, giving 20,992 drift cells, 41,984 contrast errors across two schedules and 83,968 endpoint errors across two histories. Target endpoints repeat across schedules. Final rows cross-tabulate baseline and clipped signs in negative, tied, positive order with the baseline as rows.

This retrospective test concerns two observation objectives on synthetic inputs. It supplies no estimate of visual preference, sensor noise or generalization to unseen weather.

The [continuous comparison](ClipCrossing.md) locates the change of order between the sampled gains.
