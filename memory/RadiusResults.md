# A strict but small cost for sharing one frost pair

**The proposed mean excess above 0.0001 is rejected.** In both replays, every colliding night has a feasible pair below the [specified threshold](RadiusPlan.md). This conclusion only needs the feasible upper bounds.

| Replay | Mean half separation | Mean excess lower | Mean excess upper | Above | At or below | Unresolved |
|---|---:|---:|---:|---:|---:|---:|
| 2 s | 0.1513494601 | 0.0000050157 | 0.0000095827 | 0 | 121 | 0 |
| 10 s | 0.1817102656 | 0.0000083363 | 0.0000131826 | 0 | 121 | 0 |

The first three numbers average over the 121 collisions in each replay of the same 512 synthetic training nights. The counts classify individual intervals against 0.0001. All intervals reached the requested width before the split limit. Half separation is the best worst-case error if a forecast can output an arbitrary joint response. Excess measures the additional error when it must give one parked and one idling frost value through the analytic material.

The [exact midpoint](ChordResults.md) is impossible in every case, yet an oracle can come close. The much larger half separation remains even for that oracle because the arrival byte merges the two histories. The oracle knows both targets and optimizes each night separately. A deployed predictor may do worse.

The [search](radius_score.py) archives [each feasible pair and bracket](radius.txt). This [reader](radius_report.py) reconstructs the distances with the original material and scalar summation. The lower bounds rely on the floating-point search. The threshold has no established visual meaning. No held-out nights, neural materials or player observations enter this comparison.
