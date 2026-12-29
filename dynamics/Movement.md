# Which estimate does a finer reference approach?

Retrospective diagnostic for the published simulated windshield pilot. Predictions are held fixed. Use both weather orders of the 128 pairs in each evaluation group after 180 seconds idling. We compare a streaming predictor and a 60-second solver against references computed at 10 and 2 seconds. All distances are in unitless frost intensity.

Imagine joining each old reference r to the new reference s with a straight line. For a fixed prediction x the length spent approaching x is the distance to the projection of x on the segment, measured from r. Once the segment crosses x, any remaining length counts as moving away. Write d for mean |s−r|, a for mean |x−r| and b for mean |x−s|. The total approaching length divided by total movement is

    (d + a − b) / (2d)     for d > 0.

This follows because approaching and receding lengths add to |s−r| and their difference is |x−r|−|x−s|. Rows with no movement contribute zero length. This fraction weights rows by their displacement. It cannot tell us the fraction of cases that improved. The segment describes the two endpoint values only. Intermediate solver steps need not lie between them.

| Group | Mean absolute reference movement | Toward 60 s solver | Toward streaming predictor |
|---|---:|---:|---:|
| Ordinary | 0.01547 | 0 to 0.017% | 57.14 to 57.21% |
| Longer events | 0.00847 | 0 to 0.030% | 55.42 to 55.56% |

Allow ±0.000005 for each input from dynamics/results.txt and round the percentage bounds outward. In both groups the displayed increase in coarse error exceeds the displayed movement by 0.00001. Using those rounded centers alone would contradict the triangle inequality. The intervals above retain only feasible nonnegative distances. These are arithmetic enclosures, not statistical intervals.

The reference change moves almost entirely away from the 60-second solver. It moves only modestly more toward the learned predictor than away from it. This asymmetry helps explain a shift in relative error. It cannot establish convergence to real glass behavior or the value of using the model to choose an action.

The reported difference in idle mean absolute error (streaming minus solver) shifts from −0.01339 to −0.03108 on ordinary pairs and from +0.00822 to −0.00118 on longer events. Both paired 95% intervals for longer events include zero. The point ranking reverses there without demonstrating a reliable win. Only the ordinary comparison against 2 seconds has a paired interval excluding zero among these four. For arrival and parked error the solver wins all four point comparisons.

The threshold-defined near-equal subset also changes when the reference changes. Streaming produces large false contrasts on 5/16 and 4/18 ordinary pairs under the two references, respectively. A difference in these rates need not describe individual corrections. All strong signed contrasts favor wet-first within each reference and group. A constant positive sign matches that aspect of the score.

## Checks

From the repository root run the following with assertions enabled. The first three scripts use the archived text and the fourth reads the saved predictions. No refit or new bootstrap is needed for this check.

```sh
python3 -B dynamics/movement.py
python3 -B dynamics/test_movement.py
python3 -B dynamics/test_idle.py
python3 -B dynamics/direct_rows.py
```

The bounds use the [printed results](results.txt). Independent checks enumerate projection examples and feasible envelope corners in half-last-place units. The summary check compares signs, counts, rounding and intervals. A separate calculation projects each archived prediction onto the corresponding reference segment and checks the four table entries below.

| Group | Toward 60 s solver | Toward streaming predictor |
|---|---:|---:|
| Ordinary | 0.00000% | 57.17261% |
| Longer events | 0.00002% | 55.49564% |

Percentages are rounded to five decimal places. The tiny positive movement toward the solver in longer events is retained. Both the segment calculation and the mean-distance identity use the same saved predictions. This checks the arithmetic without providing independent validation of either reference.

The original order-contrast report uses adjacent differences. In the published paths fit.py checks consecutive group identity, shared split, swapped weather and wet-first ordering. dynamics/stream.py checks input hashes, corresponding finer rows and split positions before taking paired differences. A free-standing shuffled export would need explicit matching by group and weather order. Shuffling it into the positional helper would violate that helper's preconditions.
