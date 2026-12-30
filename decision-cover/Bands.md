# How many choices can change when a forecast moves?

A predictor gives two possible outcomes for each of two trips. A trip succeeds if its outcome lies in a specified interval. A small change to one outcome can affect several overlapping intervals. Counting the easiest choices to change separately can overstate how many a single revised predictor can change together.

For example, take two equally likely outcomes per trip. The first trip predicts 1 and 2. The second predicts 1 and 3. Consider three unit-width bands whose left endpoints are 0.5, 1.5 and 2.5. Stay home unless a trip has success probability strictly above one half. Break a tie between successful trips in favor of the first.

Initially the decision is home in all three cases. At any one band it takes just one additional branch hit to choose a trip. If we could edit the three decisions independently, three hit changes would suffice to change all three choices. Yet changing the integer outcomes while keeping each branch attached to one outcome can change **only one choice** with this budget. Each trip needs both branches in the same band to win, and the bands are disjoint on the integer inputs. Moving a branch between occupied positions costs one lost hit and one gained hit. Each trip needs such a move to win anywhere. One move is possible, two are too expensive.

## A bound that handles ties

Let each action's score be the sum of its successful branch weights, with a fixed score for staying home. Maximize score with a fixed priority order. For a fixed question and a change from one predictor to another, let cᵢ be the total weight of branches of action i that switch hit status. Home has cost zero. A score can change by at most its own cᵢ. If the old winner i loses to j, their old score gap is at most cᵢ+cⱼ, with strict inequality required if i has priority over j. This follows by subtracting the two new scores. A tie in the old scores can leave this bound at zero even though a decision change requires an actual edit.

For positive integer weights in common units, the exact minimum local cost has a simple form. For each challenger j, collect the weights of old hits of i and old misses of j. The allowed edits remove the former or add the latter. Find the smallest subset sum at least the old gap, plus one unit in the required threshold if i has priority. Ignore unreachable challengers. Take the minimum over j.

To see necessity, consider the eventual winner. Any edits outside the two actions have no effect on their comparison. Removing edits that hurt the challenger can only help it displace i. For sufficiency, making just the chosen edits displaces i even if some third action wins. This result allows arbitrary replacement indicators for one question.

For equally weighted questions, sort these minimum costs and take the largest prefix affordable under a total budget. Every changed question consumes at least its local minimum, so the prefix length is an upper bound. It is exact for independently editable questions. A predictor that must answer all questions with the same outcomes can face additional constraints.

## Endpoint consistency

We used endpoints 0 through 4 for each of four labelled outcomes. A left endpoint t counts an outcome x as a hit when t ≤ x ≤ t+1. For discrete questions use the four integers from 0 through 3. For continuous questions integrate over [0,3]. Every indicator is constant on each of the three open unit cells. The integer endpoints have zero continuous measure, but contribute to the discrete sum. We report totals without dividing by the number of questions or interval length.

The two branches of each trip each carry two quarters. A branch hit changing at one question costs two quarter units. In the continuous case a unit cell has length one. For each of the 625 old predictors we considered all 625 replacements, including the identity. We measured the largest number of decisions changed at total cost **at most** each integer budget from zero through 32 for discrete questions and through 24 for the three open cells.

| Questions | Old predictor and budget pairs | Raw gap bound too high | Local minimum bound too high | Largest excess of local bound |
|---|---:|---:|---:|---:|
| Integer starts | 20,625 | 8,834 | 6,352 | 2 |
| Open cells | 15,625 | 13,484 | 9,424 | 2 |

The example above uses six quarter units and attains the largest excess. For integer starts another witness has outcomes (0,0) and (1,3) with the same budget. These counts describe the complete stated grids. They are not independent trials, and the choice of budget weighting affects their interpretation.

## Independent checks

A second calculation scans the questions from left to right. Retain which replacement branches have yet to begin, which must hit once more, and the running cost. At each step choose a subset of unused branches to begin. For discrete questions the endpoint zero can contribute an initial pending hit. Every branch must begin by the final step. For open cells each branch hits at most once and unused branches can take an outside endpoint. Retain the largest number of changes for each identical state. Future feasible completions depend only on that state, which justifies discarding smaller counts. This scan matched direct enumeration for all 36,250 predictor and budget pairs.

We separately checked the local formula on all positive integer compositions of four quarters into two or three branches, using the same weights for the two trips. Across 240 original bit patterns counted with their weight assignments, direct enumeration matched every minimum. The minimum exceeded the score gap by zero, one or two quarters in 104, 91 and 45 cases respectively.

Run the following from the repository root with assertions enabled.

```sh
python -B decision-cover/test_band_scan.py
python -B decision-cover/test_band_budget.py
```

These constructed checks concern changes of decisions. They measure neither utility under an observed outcome nor improvement in a learned transition model.
