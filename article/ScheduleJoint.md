# One timing choice for both shading channels

[Plan](ScheduleJointPlan.md) · [Policies and signed errors](schedule-oracle-joint.txt) · [Calculation](schedule_oracle_joint.py) · [Independent checks](test_schedule_oracle_joint.py)

**Four of six fitted corrections could beat the coarse solver on both shading errors with one hindsight decision per storm pair.** None could do so using only the duration and wet-spell temperature class. The same timing applied to both weather histories, both methods and every site. All other settings match the [single-channel test](ScheduleOracle.md).

We divided each change in mean error by the corresponding coarse error and minimized the larger relative change. Negative values favor the fitted correction in both channels. We also checked that both raw improvements exceeded 10⁻⁹. No fitted method or choice rule was trained during this comparison beyond reproducing the original fits.

| Fit | Duration only | Duration and temperature class | Pair identity |
| --- | ---: | ---: | ---: |
| endpoint | +10.007% | +9.640% | −2.175% |
| history | +21.148% | +11.274% | −2.521% |
| schedule | +17.828% | +8.877% | −4.339% |
| both | +15.748% | +10.210% | −2.192% |
| main | +34.220% | +30.302% | +2.385% |
| scaled | +30.003% | +25.532% | +0.561% |

For the higher interaction weight (both), optimizing separately reduced roughness and normal error by 50.020 and 1.669 millionths respectively. The joint policy retained the normal improvement but reduced the roughness gain to 43.251 millionths. Every number uses the original assignment.

## How to verify the search

We enumerated the 32 binary policies on five durations, then all 1,024 policies on the ten original strata. In the archive a 1 selects late. Groups are ordered by increasing duration and within duration by the cold flag, false first. Individual policies instead list zero-based indices of pairs assigned late.

For the pair-specific calculation, consider a weighted sum of the two relative changes with weights w and 1 − w. For any fixed w between zero and one, the larger change is at least this sum. Choosing the smaller weighted cost on each pair gives a lower bound even if timing can be randomized. The bound is a sum of minima of two lines, so its maximum occurs at an endpoint or a crossing. We compared those weights using exact fractions of the computed inputs. At the selected maximum at most one pair had a tie between distinct cost vectors. Trying both options gave a deterministic choice matching the lower bound within 10⁻¹¹ for each fit.

The independent check starts at the roughness optimum. It trades roughness error for normal improvement in order of increasing cost per unit gained, allowing a fractional last trade until the two relative changes meet or no useful trade remains. A more expensive trade before a cheaper available one could be exchanged for the same improvement at lower cost. This also checks the fractional optimum.

These are bounds on previously inspected synthetic storms. A decision based on pair identity has access to the errors being scored. The result provides no evidence that an online controller can recover those choices.

[Would a wrong timing decision undo the gain?](ScheduleFault.md)

[Can a history choose its own timing without seeing the target?](ScheduleProxy.md)
