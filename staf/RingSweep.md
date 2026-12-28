# Reversing a lighting sweep changed the weather-order decision

With four simultaneous lamp readings, only one of the [16 synthetic training instances](RingPhase.md) distinguished AB from BA at a 1% relative allowance. It still did when both histories used a forward sweep. It failed when both used a reverse sweep. If each history could independently have used either direction, **none of the 16 instances distinguished the histories at 1%**.

In these tests the weather and material continue changing while the lights are sampled. AB and BA differ only in the order of two earlier weather intervals before common forcing. Each history has six candidates from three update schedules and two material sources. Their lamp readings cover 16 fixed sites. One unknown positive gain applies across all the readings from each candidate.

## What changed at instance zero?

The target is 120 seconds after the saved endpoint. A sweep samples the four lamps at 15, 85, 155 and 225 seconds after that endpoint. Forward and reverse refer to the physical lamp order. Each reading is restored to its own lamp index before comparison.

| AB lamp order | BA lamp order | First possible overlap, instance 0 | Instances still separate at 1% |
|---|---|---:|---:|
| Simultaneous | Simultaneous | 1.01306% | 1 |
| Forward | Forward | 1.06779% | 1 |
| Reverse | Reverse | 0.96069% | 0 |
| Forward | Reverse | 0.92616% | 0 |
| Reverse | Forward | 1.10231% | 1 |
| Either | Either | 0.92616% | 0 |

Each entry takes the smallest threshold over all 36 pairs of candidates. The last row also takes the minimum over all four sequential combinations. A lower threshold means less error is needed to make two different histories agree. Simultaneous capture is a separate control.

Every change of the binary decision was a loss at instance zero. No other instance gained separation. The largest absolute changes from simultaneous were 0.05473, 0.05237, 0.08689 and 0.08926 percentage points in the four sequential rows, each at instance zero. The unrestricted sweep result changed by at most 0.08689 percentage points.

## Checks

The [calculation](ring_sweep.py) reconstructs the capture slots independently, checks every signed history difference for the original instance against the [scalar implementation](../acquisition/verify.py) and verifies that using slot order in place of physical lamp identity changes the reverse panel. It checks the 1% decisions with exact ratios of the binary64 inputs. The [full output](ring-sweep.txt) uses S for simultaneous, F for forward and R for reverse, with AB first. The final column of each instance row gives every minimizing sequential combination.

These are four-lamp calculations only. The [plan](RingSweepPlan.md) specifies no capture time for a fifth lamp. This comparison tests the threshold for distinguishing fixed synthetic histories. It does not identify a preferred acquisition direction or estimate noise in measured images.

[Two synchronized sweeps](RingRepeat.md) test the information gained by holding the candidate and gain ratio fixed.
