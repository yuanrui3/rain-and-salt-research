# Two extreme histories suffice after the next drying event

**For this synthetic stamp, keeping the two ends of the possible drying range was enough to predict the signed normal map optimally under worst-case RMS error.** The same held when drying cleared some sites and when the surface was washed. Retaining gaps between possible histories gave no further improvement for this prediction.

[Protocol published before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/e558112f9e78a885d9e94439388efd8089c39dc3/contact/Continuation.md) · [All decisions](continuation.txt) · [Counts and bounds](continuation_summary.txt)

## What the predictor remembers

A probe cannot always tell which side of a wet stamp lost more water. Save the smallest and largest drying allocations compatible with the measurement. When the next event is known, apply it to both alternatives. At each site subtract the unstamped normal from the stamped normal for each history, then average the two differences.

This average may describe no physical history. Its worst error over the possible histories equals half the distance between the two extreme maps. Even an observer who remembers the entire set cannot beat this error because both extremes must be covered. A game that needs a single physical state for the next interaction faces a [different constraint](AdmissibleResults.md).

The primary test used both depths with uncertainty of 1/256 mm per reading, followed by one second of drying at 1/16 mm per second. The prediction attained the lower bound at all 13 nominal probe positions. A control saved the feasible allocation closest to the middle of the range. Its worst error was larger by more than 10⁻⁹ at every position, but the largest increase was only 2.23 × 10⁻⁷ RMS. We have no evidence that a viewer would notice it.

## Why the two extremes worked

Averaging endpoints can fail on a curved path. An intermediate response might lie farther from the average than either endpoint. We bounded the dot product of the signed normal map's derivatives at **any two allocations**. A positive bound means that movement along one part of the path never reverses the overall progress made along another, even when individual normal components change direction.

The [interval calculation](continue_surface.py) used 16 pieces and all 136 unordered pairs with repetition for each event. The two partial drying thresholds fell exactly at the midpoint of the path. We included derivatives on both sides of each transition. The smallest lower bound over the five nonconstant events, divided by 221 sites, was about 1.85 × 10⁻⁷. Full clearing gave the constant zero response. Integrating these bounds [proves the midpoint guarantee](Continuation.md) for every closed nonempty subset of this path. The proof covers both the original sets and their interval hulls. It also makes the one-history control's larger endpoint error its exact worst-case error.

## Sensitivity checks

Each row uses the same 260 observations selected for maximum ambiguity spanning five instruments, four noise settings and 13 positions. The primary 13 belong to Dry. All 260 predictions in each row attained the bound for both sets. No case was unresolved. The count column compares one saved feasible history to the two-history prediction at 10⁻⁹ RMS. The last column gives the largest within-report difference. The maxima in other columns may come from different reports.

| Event | Larger error with one history | Maximum optimal RMS | Maximum one-history RMS | Maximum increase |
|---|---:|---:|---:|---:|
| Dry | 202 | 0.00025253 | 0.00045470 | 0.00022735 |
| Hold | 215 | 0.00025859 | 0.00046591 | 0.00023295 |
| Wash | 202 | 0.00023382 | 0.00042102 | 0.00021051 |
| Left | 215 | 0.00029161 | 0.00052160 | 0.00025247 |
| Right | 215 | 0.00044413 | 0.00081003 | 0.00040501 |
| Clear | 0 | 0 | 0 | 0 |

There were 45 singleton observations. Complete removal erased the effect for all 260. These are constructed cases on one analytic surface. Both alternatives have access to the original films, the model and the next event. We have not tested optimal single-history storage, a fixed number of bits, updates from another probe reading, a learned shader or real water flow.

## Reproduction

Run the following from the repository root. The [independent check](verify_continuation.py) reconstructs the scalar material on a grid and at report extremes and control points, checks the roughness ordering and normal derivatives, recomputes interval product minima and checks every decision. [Mutation tests](test_continuation_report.py) inject a reversed signed response, missing depth clipping and three incorrect labels.

```sh
python -B contact/test_enclose.py
python -B contact/test_continuation.py
python -B contact/continuation.py
python -B contact/verify_continuation.py
python -B contact/continuation_summary.py
python -B contact/test_continuation_report.py
python -B contact/test_continuation_text.py
```

The [report](continuation.txt) gives event, error setting, nominal centre, instrument, set and hull decisions, their negative witnesses if any, reason, saved control parameter, lower and upper bounds on optimal error and control error in units of 2⁻⁶⁴, and the control comparison. The [summary](continuation_summary.txt) gives the same error scale followed by a decimal estimate. Raw dot product lower bounds use units of 2⁻¹²⁸ before division by site count.
