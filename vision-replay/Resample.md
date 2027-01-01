# A table can appear to show clearing before the evidence arrives

In one synthetic example a linear estimate at **1.035 s** calls the glass clear. The first clear camera sample becomes available at **1.075 s**. The apparent 40 ms head start disappears when the evaluator waits for the inputs. The delayed estimate keeps the original target time and reports a separate issue time.

This is a [controlled time conversion](ResamplePlan.md). The [OpenLKA methods](https://openlka.github.io/) describe nearest sampling of states and interpolation of continuous quantities onto a 100 Hz speed clock. The [repository](https://github.com/OpenLKA/OpenLKA) describes 20 fps forward video. These descriptions motivate the two rates. We did not verify a specific lane channel's timestamp, interpolation rule or availability delay. The calculations below use invented binary observations only. They do not evaluate OpenLKA, openpilot or a car.

## One 300-row example

An ideal sensor reports obstruction every 50 ms through 1.000 s and clear glass starting at 1.050 s. Each capture arrives 25 ms later. We form a 10 ms table with ticks offset by 5 ms, using all ticks from 0.5 s inclusive to 3.5 s exclusive. A value of exactly 1/2 still counts as obstructed.

| Method | Unavailable inputs at issue, rows | Later captures than target, rows | Distinct frames | Values changed | Votes changed | First clear target, ms | Earliest feasible report, ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| Latest available | 0 | 0 | 61 | 0 | 0 | 1,075 | 1,075 |
| Latest capture | 120 | 0 | 60 | 2 | 2 | 1,055 | 1,075 |
| Nearest capture | 240 | 120 | 61 | 4 | 4 | 1,035 | 1,075 |
| Linear | 300 | 300 | 61 | 7 | 4 | 1,035 | 1,075 |
| Linear, held for inputs | 0 | 300 | 61 | 7 | 4 | 1,035 | 1,075 |

Value and vote changes compare against the latest available sample **at the same original table tick**. An unavailable input matters even when the eventual value agrees. The latest-capture rule uses no future capture yet still requires unavailable information on 120 rows. Held interpolation uses later captures for retrospective estimates and makes no premature reports.

At 1.035 s the interpolation gives the last obstructed reading 30% weight and the next clear one 70%. The latter arrives at 1.075 s. Independent physical clearance could have occurred anywhere in (1.000, 1.050] s. Relative to that event the first clear target ranges from 15 ms early to just under 35 ms late. A feasible report is 25 ms to just under 75 ms late. A timestamp on the table alone cannot establish early detection.

## Across the grid

The [full results](Resample.csv) cover ten grid phases, four delays and five methods. Each row summarizes 300 estimates. These are alternative conversions of a single manufactured transition. They are not independent trials.

* The latest-available rule and held interpolation never require an unavailable parent at the stated issue time. With zero delay, latest capture also agrees exactly with latest available.
* With 55 ms delay every target tick under ordinary linear interpolation requires unavailable evidence. At phase 5 ms, flipping all unavailable observations changes 299 of 300 estimates. The midpoint at 1.025 s stays at 1/2 because the two flipped inputs exchange values. Flipping either one alone changes the estimate. A single bulk mutation can therefore miss a dependency.
* The first clear nearest and linear targets range from 1.026 through 1.035 s. At 1.025 s nearest selects the earlier capture and linear returns 1/2, so both still indicate obstruction. Their first feasible clear reports are always at 1.050 s plus the input delay.

## Reproduction and columns

Run `python3 -IB verify_resample.py` here. The [search](resample.py) enumerates captures on integer nanosecond clocks and uses rational weights. The [independent calculation](verify_resample.py) uses the five repeated residues of a 10 ms grid modulo 50 ms. For example, at phase 5 the residues are 5, 15, 25, 35 and 45 ms. With 25 ms delay only two residues leave the preceding capture unavailable, hence 2 × 60 = 120 rows. Nearest matching also uses the next capture on the final two residues.

In the CSV, `clear_target_ns` is the timestamp being estimated, `clear_issue_ns` the declared release, `clear_evidence_ns` the earliest arrival of all inputs for a clear estimate and `clear_feasible_ns` the earliest release respecting both the declaration and the inputs. The signed lag columns subtract the latest and earliest possible clearance times on an integer nanosecond grid. `suffix_changes` counts changes after flipping all observations unavailable at issue. The separate single-input test checks every row with an unavailable dependency.
