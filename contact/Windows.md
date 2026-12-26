# Keeping contact events when observations are infrequent

The [sampling experiment](SamplingResults.md) showed that snapshots can hide load interruptions. A simulator that processes every tick can instead retain a short summary between observations. This requires access to the dense flags before discarding them. It cannot repair a sparse log.

Consider two invented streams, LLLLCCC and LULLCCC. L marks load, U a measured interval with neither load nor clearance, and C a clear tick. At ticks 0, 3 and 6 both streams read L, L, C. Only the second has an interruption. A tick with missing feedback cannot be treated as U.

## Merge consecutive windows

Take a single run, object and site with validated flags on every tick. Use a half-open window [start, stop). Store the first and last loaded ticks, the number of loaded ticks, the number of contiguous loaded runs, and the first tick of the final uninterrupted clear suffix. For an empty suffix store stop. A window without load has no first or last loaded tick.

When two adjacent windows merge, keep the earliest and latest load across both and add the loaded counts. Add the run counts, subtracting one exactly when both sides of the join are loaded. Use the right clear suffix unless the entire right window is clear, in which case extend the left suffix. Each rule reconstructs the exact field for the concatenated stream. Consequently both parenthesizations of any three adjacent windows give the same result.

Count each nonempty gap between loaded runs as one interruption. After a load has occurred, the later of the clearance cutoff and the suffix start is the first sustained clearance tick if enough observations remain. Otherwise report it as unavailable. For the [pilot definition](PilotPlan.md) the cutoff is 1500 and one tick through the fixed end suffices. This time is retrospective. A subsequent contact can invalidate an earlier estimate if the observation horizon extends.

Run `python contact/test_window_summary.py`. For all 3,279 strings of one through seven ticks it checks the [summary](window_summary.py) against a direct suffix search and pattern counts, with four cutoffs and two minimum lengths. It checks every split into two or three nonempty windows. These are invented streams. This procedure does not validate forces, distinguish eviction from recovery, preserve individual interruption durations in general or certify the contents of any private log.

The [archived pilot protocol](WindowPlan.md) fixes the window boundaries and reference checks for a separate replay.

The [replay results](WindowResults.md) matched the dense reference in every tested partition. The encoder consumed every tick.

Preserving these events does not generally preserve depth. An [invented pressure comparison](PressureBounds.md) gives equal impulse and peak pressure yet opposite decisions at a depth threshold.
