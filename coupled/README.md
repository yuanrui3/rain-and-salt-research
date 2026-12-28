# Does a better material rescue a poor prediction?

**The end-to-end comparison missed its goal.** The material network approximated the synthetic target well. It faithfully preserved some implausible frost that came from the weather predictor. Keep the physical solver as the default research baseline and retain the engine’s authority over where a material can appear.

[Frozen plan](Plan.md) · [all 36 comparisons](results.txt) · [release diagnostic](melt.txt) · [Independent scoring check](CoupledAudit.md) · [Which choices change the action result?](CoupledAuditGuide.md)

Each split has 128 nights in both orders. After the two alternative three-minute decisions, the predicted intensities control the same synthetic ice material at the same surface points. All errors use two-second simulated intensity and the analytic material as reference. Order error is the mean absolute error of a signed roughness difference between weather orders. Action error uses the difference between idling and parking. Smaller values are better.

| Nights | State | Appearance | Idle roughness error | Idle normal error | Order error | Action error |
|---|---|---|---:|---:|---:|---:|
| Ordinary | 2 s | Quadratic | .01266 | .402° | .01604 | .00922 |
| Ordinary | 2 s | Neural | .00073 | .048° | .00091 | .00051 |
| Ordinary | 60 s | Neural | .04825 | .350° | .09237 | .04926 |
| Ordinary | Streaming | Neural | .03477 | .256° | .06229 | .04081 |
| Longer | 2 s | Quadratic | .01450 | .466° | .01745 | .00664 |
| Longer | 2 s | Neural | .00084 | .056° | .00101 | .00037 |
| Longer | 60 s | Neural | .03070 | .244° | .06065 | .03200 |
| Longer | Streaming | Neural | .03086 | .236° | .05691 | .03920 |

With accurate input the network improves on a fitted quadratic for every listed endpoint. The analytic formula itself has zero target error. It uses a tanh ridge and the network uses tanh activations. This is a favorable synthetic approximation task. On ordinary events the streaming predictor reduces three errors relative to coarse physics under the same network. The action interval crosses zero. On longer events all four intervals cross zero and the mean roughness and action errors favor coarse physics. Intervals condition on one training run and four phase seeds. The [streaming update](../dynamics/README.md) is fixed and only its output is learned.

## What the zero-input test missed

After the initial run we inspected cases in which both the two- and ten-second simulations had exactly zero frost intensity after idling. This **post hoc** diagnostic reused the pilot’s 0.20 cutoff for a large discrepancy. The [streaming predictor left more than 0.20](melt.txt) in 6 of 97 ordinary and 5 of 84 longer clear histories. Its highest residual was 0.963. Coarse physics exceeded that threshold in zero cases. Each history is one permutation. The 181 clear histories belong to 174 nights.

The network always releases detail when *given* zero or an empty external mask. A learned intensity alone can fail to reach zero at the right time. The full-support test deliberately prevents the correct mask from hiding state errors. Real engine coverage can suppress an erroneous residual. Measure state errors before gating and material errors after gating separately.

## Reproduction

Use the saved [state outputs](../dynamics/predictions.npz) and [material weights](../materials/calibration.npz) or regenerate each using its own README. From the project root with NumPy run

```sh
python3 -B coupled/run.py
python3 -B coupled/melt.py
```

A separate [pond cell experiment](../transition/README.md) tests freeze and thaw using its own simulated state.
