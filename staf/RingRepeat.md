# When did a second sweep help?

Requiring one gain ratio across both sweeps increased the weather-order threshold on eight of 16 training instances. **None of those increases changed the answer at 1%.** Only the original instance separated AB from BA under all three rules.

The [earlier comparison](RingSweep.md) asked what could be learned from a single lighting sweep of known or unknown direction. Here we observe both directions. The two sweeps are synchronized replays from the same saved endpoint. The materials continue evolving. We assume two sets of readings with common capture times, not a second sweep taken later.

## Three questions about the same readings

Let F(i) and R(i) be the forward and reverse relative error thresholds for candidate pair i. Each of the 36 pairs chooses a material source and update schedule for AB and independently for BA.

| What must agree across the two sweeps? | Smallest allowance permitting a match | Instances separating at 1% |
|---|---|---:|
| Neither the candidate pair nor the gain ratio | Larger of the two separate minima | 1 |
| Candidate pair only | Minimum over i of max(F(i), R(i)) | 1 |
| Candidate pair and gain ratio | Minimum over i after combining all 128 readings | 1 |

Each restriction can only raise the threshold or leave it unchanged. Keeping the pair fixed never raised it in this fixture. Also requiring a common gain ratio raised it most on instance 7, from 0.83615% to 0.84650%, about 0.01035 percentage points. On instance 8 the minimizing pair changed from continuous neural AB versus one-step neural BA to continuous reference AB versus one-step neural BA.

## Why combining lamps can change the result

For a fixed pair the threshold grows with the range of log brightness ratios. Separate gains let each sweep use its own range. A common gain compares the largest and smallest log ratios across both sweeps. If those extremes occur in different sweeps and neither sweep alone spans both, the combined threshold grows.

Of 576 pair comparisons, 251 showed this increase. They share sites, histories and parameter choices. The count does not describe independent replications. The [full table](ring-repeat.txt) reports changes per instance and every minimizing pair. Candidate labels give the schedule (1, 4 or continuous C) and source (reference r or neural n), with AB first.

The [check](ring_repeat.py) compares the log-range formula with gain interval intersection, checks 1% decisions with exact binary64 ratios and verifies that duplicating a sweep leaves its threshold unchanged. The [plan](RingRepeatPlan.md) follows inspection of the single-sweep results. This comparison concerns the gain assumption and the specified signals. No real exposure or camera noise was measured.

[Rounded readings](RingCodes.md) test how finite precision changes the simultaneous panel comparison.
