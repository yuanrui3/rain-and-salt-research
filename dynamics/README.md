# A streaming frost predictor

Exploratory CPU experiment · 18 December 2026

**Decision.** Keep the physical solver as a live competitor. The learned readout gets the order of the largest effects right, but on 5 of 16 ordinary pairs it invents a large difference where the reference shows almost none. A stable memory can preserve a mistake.

## Design

The [frozen pilot](../DATA.md) has 512 training pairs and two evaluation groups of 128 pairs each. The ordinary group uses the same ranges as training. Longer events last 36–55 minutes versus 10–35 in training. Both weather orders and both actions always stay together. The pilot splits were previously inspected, so these remain exploratory comparisons.

For each constant segment, summarize nine signals at three decay times of 150, 600 and 2,400 seconds. Inputs are a constant, temperature, humidity, wind, cloud, rain rate, rain presence, degrees below freezing and heater status. The 27 channels start at zero. Keep the initial glass temperature as a separate scalar. For forcing x, time constant τ and interval d in seconds, update each memory as follows.

    memory_next = memory + (1 − exp(−d/τ)) × (x − memory)

One shared scalar readout with 32 tanh hidden units and a sigmoid output predicts intensity on arrival and after either 180 seconds parked or 180 seconds idling. The readout sees the current memory and initial temperature. Train on 10-second labels only, with training-only normalization, seed 205, 400 full-batch Adam epochs and soft binary cross entropy. [The baseline code](../fit.py) is reused directly for ordered and unordered regressors. Those have three outputs and different input dimensions. Matching width and seed does not match parameter count or execution cost.

## Findings

Mean absolute errors in unitless frost intensity against the 10-second replay follow. Order error measures the absolute discrepancy in **wet-first minus cold-first** after idling. Action error measures the absolute discrepancy in **idle minus parked**.

| Group and predictor | Arrival | Parked | Idle | Order | Action |
|---|---:|---:|---:|---:|---:|
| Ordinary · streaming | .03684 | .03004 | .07693 | .13702 | .09042 |
| Ordinary · order bit + weather | .05057 | .04026 | .08573 | .15757 | .10529 |
| Ordinary · 60-second solver | .00327 | .00187 | .09031 | .17752 | .09213 |
| Longer · streaming | .04301 | .03410 | .06640 | .12513 | .08399 |
| Longer · order bit + weather | .09396 | .06236 | .07158 | .14258 | .10427 |
| Longer · 60-second solver | .00400 | .00307 | .05817 | .11576 | .06124 |

The ordinary idle difference against the coarse solver is −.01339 with a 95% paired bootstrap interval of [−.03449, +.00770]. On longer events that difference is +.00822 [−.01311, +.02928]. Against the 2-second replay with unchanged weights, the ordinary difference is −.03108 [−.05437, −.00790] and the longer difference is −.00118 [−.02370, +.02095]. This sensitivity to the reference step matters. Coarse physics performs far better on arrival and while parked. Intervals resample whole pairs 5,000 times and exclude uncertainty across training runs. [Full results](results.txt) include the unordered control.

[How the reference moved](Movement.md) separates displacement toward and away from each fixed estimate. In the longer group, 55.50% of the total reference displacement went toward the streaming prediction and less than 0.001% went toward the solver prediction. The change in point ranking depends on both effects. Both paired intervals for the longer group include zero.

Every large idle contrast (absolute gap above .20) favored wet first, allowing a shortcut. Among near-equal pairs (absolute gap at most .02), streaming predicted a gap above .20 in magnitude in 5/16 ordinary and 1/16 longer pairs against 10-second labels, compared with zero for the coarse solver. These thresholds describe pilot behavior. They carry no calibrated perceptual meaning.

Splitting **every** constant block into 2, 4 or 8 pieces, including the 180-second heater intervention, changed the predicted intensity by at most 9.09 × 10⁻¹¹ on this CPU. Exact composition follows from fixed exponential decay. The experiment trains the readout alone. It cannot establish a learned physical transition, accuracy at unlabeled intermediate times, a compute advantage or generalization beyond these artificial three-block histories. New trials need more varied storms, sign reversals and near-equal controls.

## Reproduction

From this folder use Python 3 with NumPy and assertions enabled.

    python3 -B stream.py

The script validates input hashes, split membership, matching histories and coarse labels across both replays, heater duration, branch isolation, output ranges and subdivision consistency. It writes [predictions.npz](predictions.npz) in the order of [pairs.jsonl](../pairs.jsonl). Load using `np.load("predictions.npz", allow_pickle=False)`. Keys `group`, `split` and `wet_first` identify rows. For each of `stream`, `ordered`, `unordered`, `coarse` (60 s), `fine` (10 s) and `finer` (2 s), the array has shape (1536, 3) with columns arrival, parked, idle. Reserve `finer` for evaluation. Predictions on training rows are in-sample. Keep downstream evaluation on separate groups. These intensities describe a simulated windshield and must not be interpreted as pond-ice thickness or material capture data.
