# When does an observed path reveal enough?

The [two upward steps](OnePath.md) are sufficient with sites 0, 1, 4, 7, 11 and 13, even if one is missing. The same sites also work after two downward steps. More generally, this panel succeeds exactly when the observed path spans at least two units within the 16-tick limit. Here span means the highest visited offset minus the lowest, including the starting offset zero. The moves must be known and the remaining contrasts exact.

## Fixed sites before the path is known

There are 8,008 six-site panels. We require every pair of past displacements to remain distinguishable after deleting any one site. The [follow-up](PassivePlan.md) reuses the eight-bit neural tables and one common displacement among 33 possibilities.

| Visited offsets | Successful panels |
|---|---:|
| 0, 1, 2 | 10 |
| −1, 0, 1 | 10 |
| −2, −1, 0 | 11 |

Nine panels work on all three intervals. The earlier upward panel is the first in index order. Every path spanning at least two units contains one of the three intervals because each move changes the offset by at most one. Extra readings cannot destroy a distinction. No six-site panel works on a path spanning less than two units. Such a path supplies at most the information from one move, even if the same two positions recur many times.

## An illustrative walk

Give a downward move, a wait and an upward move equal independent probabilities at each tick. A path of span below two stays entirely within either {−1, 0} or {0, 1}. In each interval there are two possible next positions at every tick. Only the all-wait path belongs to both sets. Thus 2ᵗ⁺¹ − 1 of the 3ᵗ paths must fail. The earlier panel attains the resulting upper bound for every tested length.

| Ticks | All paths | Earlier panel successes | Best successes | Optimal panels |
|---|---:|---:|---:|---:|
| 2 | 9 | 2 | 2 | 9 |
| 4 | 81 | 50 | 50 | 9 |
| 8 | 6561 | 6050 | 6050 | 9 |
| 16 | 43046721 | 42915650 | 42915650 | 9 |

At two ticks the distinction is especially clear. Choosing two upward moves guarantees separation. Under the stipulated walk only two of nine paths suffice. These are counts under invented motion, not field probabilities for weather or material recovery.

Run `python -B contact/test_passive.py`. The [calculation](passive.py) tracks the current offset and both extrema. The [check](test_passive.py) counts trajectories confined to each interval and uses inclusion and exclusion to recover exact extrema. It also enumerates all five-site projections to verify every required deletion on the minimal intervals.

The [same six sites](PanelTransfer.md) failed to give this guarantee on three other synthetic surface phases.
