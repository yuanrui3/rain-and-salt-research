# Transport helped the average on five motions but missed the accuracy target

Moving the chord into the midpoint tangent plane [helped on one axis](FrameHold.md). On five further motions it lowered RMS chord jumps in all 40 matched comparisons. **Only the x rotation met the full criterion.** Four motions had at least one frame above the maximum endpoint angle of 0.01°. All relative drift errors stayed below 5.77%.

Each row covers the same four synthetic training fields and two policies. The two representations shared every header. Changes below are relative reductions in RMS chord jump with transport. Failure counts are frame occurrences across eight paths of 81 poses per row. An increase in the largest jump counts once per path.

| Motion | RMS reduction | Higher peak out of 8 | Failed frames before → after | Retention with transport |
|---|---:|---:|---:|---|
| x | 14.95–34.56% | 8 | 0 → 0 | Lower RMS in all four |
| Diagonal | 22.73–41.82% | 7 | 16 → 11 | Lower in all four |
| Twist | 0.017–0.069% | 0 | 16 → 16 | Four ties |
| Loop | 3.08–12.01% | 6 | 3 → 4 | Lower in all four |
| Mixed | 0.008–0.363% | 6 | 0 → 1 | Higher in all four |

The small differences for twist and mixed motion make a practical benefit uncertain. Retaining the previous frame also gave different outcomes depending on the motion. These results do not support a uniform improvement in the largest jump, end-to-start consistency or perceived animation quality.

The first implementation incorrectly expected a jump tensor without the schedule dimension. Its shape assertion stopped scoring before any result rows. The corrected reduction includes both schedules. See the [plan](MotionTransferPlan.md), [paths](motion_paths.py), [scorer](motion_transfer.py), [independent rotation and decision checks](test_motion_transfer.py) and [field scores](motion-transfer-checked.txt).
