# One storm can change which event is best to refine

With a one-hour step limit and a ten-second reference, refining the dry spell beat refining the initial preparation by **0.114 µm** in mean thickness contrast error. The dry spell won on 20 pairs, lost on 31 and tied on 113. Removing just one suitably chosen pair reversed the mean advantage to a deficit of **0.806 µm**.

The [single-event comparison](EventRepair.md) found the same winner under all three fine references at the hourly limit. Each ranking against preparation could reverse after one omission. Under the one-minute limit preparation won. It kept its advantage over every alternative after any five omissions. Six could let the wet event overtake it.

## How to read the table

P is preparation, W the wet event, D the dry event and S the shared final interval. None leaves all four coarse. For each of 164 synthetic training pairs we average the absolute contrast error across the two schedules. The advantage is the alternative’s error minus the winner’s. Positive values favor the winner. The tie band is 10⁻⁹ mm.

Both advantage columns are in micrometres. The second gives the smallest retained mean after removing one whole pair. The last column is the minimum number of omissions that can end a strict win. In every row the same count also permits a strict loss. Each row permits a different choice of omitted pairs.

| Fine / coarse | Comparison | Wins / ties / losses | Mean advantage | Worst after one | First reversal |
|---|---|---:|---:|---:|---:|
| 10 s / 1 h | D vs None | 19 / 114 / 31 | 3.198207 | 1.893158 | 4 |
| 10 s / 1 h | D vs P | 20 / 113 / 31 | 0.113954 | -0.805900 | 1 |
| 10 s / 1 h | D vs W | 28 / 111 / 25 | 3.085368 | 1.472101 | 3 |
| 10 s / 1 h | D vs S | 18 / 114 / 32 | 3.246079 | 1.941324 | 4 |
| 2 s / 1 h | D vs None | 19 / 114 / 31 | 3.188705 | 1.879816 | 4 |
| 2 s / 1 h | D vs P | 20 / 113 / 31 | 0.098839 | -0.823557 | 1 |
| 2 s / 1 h | D vs W | 28 / 111 / 25 | 3.081243 | 1.463189 | 3 |
| 2 s / 1 h | D vs S | 18 / 114 / 32 | 3.237384 | 1.928793 | 4 |
| Continuous / 1 h | D vs None | 19 / 114 / 31 | 3.186325 | 1.876475 | 4 |
| Continuous / 1 h | D vs P | 20 / 113 / 31 | 0.095054 | -0.827977 | 1 |
| Continuous / 1 h | D vs W | 28 / 111 / 25 | 3.080212 | 1.460960 | 3 |
| Continuous / 1 h | D vs S | 18 / 114 / 32 | 3.235205 | 1.925655 | 4 |
| 10 s / 60 s | P vs None | 25 / 126 / 13 | 0.043844 | 0.032090 | 8 |
| 10 s / 60 s | P vs W | 42 / 112 / 10 | 0.060506 | 0.048417 | 6 |
| 10 s / 60 s | P vs D | 42 / 112 / 10 | 0.058208 | 0.044036 | 9 |
| 10 s / 60 s | P vs S | 25 / 126 / 13 | 0.054004 | 0.042313 | 9 |

For a fixed number of omissions, discard the largest advantages to minimize the retained mean. Exchanging a larger retained value for a smaller omitted one can only lower that mean. The [calculation](event_influence.py) sums retained values in ascending order. The [second check](test_event_influence.py) recomputes errors from individual branches, subtracts the largest advantages from the total and checks all 164 individual omissions. Both use the same state trajectories.

The [retrospective design](EventInfluencePlan.md) holds predictions fixed. These are worst cases, without a probability model for missing storms. The [earlier twenty-omission guarantee](Omissions.md) concerns repairing the entire prefix versus the final interval or doing nothing. It does not select a single event within the prefix.
