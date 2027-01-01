# The location of one frame error can reverse a comparison

**One incorrect but available camera pair among 122 predictions suffices in this constructed example.** Move that same error from a stable interval to the last obstructed sample. The entire pairing report and every joint exposure histogram stay identical. The ranking of two deliberately simple estimates reverses if the evaluator labels them with the latest available images.

The [plan](PlacementPlan.md) deliberately places the two methods' only disagreement just before the transition. The estimates use a separate synthetic binary sensor. At 6 seconds a current estimate says clear while a one-second persistence estimate still says obstructed. They agree at the other four anchors. Neither uses the recorded lane fields. All 240 variations retain identical acquisition windows and sensor estimates.

The reference image ends at 6.000 s. Clearance occurs at 6.025 s. The next image spans 6.046 to 6.050 s and its message is logged at 6.055 s. A model message delayed 54 ms still has the original image as the latest. At 55 ms or 56 ms the next image is available. Both exposure clocks are valid. Only the original ID refers to the correct observation.

| Label selection | Delayed anchor | Brier difference | First two clear seconds, positive-rate difference | Recovery samples |
|---|---|---:|---:|---:|
| Recorded IDs | Any | −1/5 | 0 | 2 |
| Latest available, 54 ms | Any | −1/5 | 0 | 2 |
| Latest available, 55 or 56 ms | 6 s | +1/5 | +1/3 | 3 |
| Latest available, 55 or 56 ms | 8 s | −1/5 | 0 | 1 |
| Latest available, 55 or 56 ms | All other placements | −1/5 | 0 | 2 |

Differences are persistence minus current. Each delay had 80 placements. At each of 55 and 56 ms one placement flips the Brier comparison, another changes only the recovery denominator, and 78 have no score change. The ordinary 25 ms reference and all 80 placements at 54 ms agree. The design counts do not estimate frequency in a recording.

An independent check needs only the two boundary intervals. With IDs the labels over seconds 5 through 9 are 11000. Persistence matches them, while current gives 10000. Replacing the 6 s image changes the labels to 10000 and adds a false positive for persistence to the two original recovery samples. Replacing the 8 s image instead moves one of those samples past the 8.025 s endpoint without changing its clear label.

Use the [aggregate check](ExposureAudit.md) to flag mismatches. Bind each label to its original image pair before scoring. Matching aggregate counts between two evaluations cannot establish this binding. The example measures a labeling error in a manufactured replay. It does not measure model performance on a drive.

Run `python3 -IB placement.py` from this directory. The [fixture](placement.py) checks exhaustive latest-message selection against the analytical 55 ms boundary. The explicit exception-list assertions were added after observing the first run.
