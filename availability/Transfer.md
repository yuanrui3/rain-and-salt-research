# Which material details are actually held out?

## Two fits, two different splits

The [forecast split](../forecast/Plan.md) excludes entire nights from the scalar regression. With zero-based night i, its excluded fold is floor(i/4) modulo four. The [surface evaluator](../coupled/run.py) uses material seed 100 + (i modulo four). This seed changes the phases of the [four anchored waves](../materials/ice.py). It also selects one of four sets of 64 sampling positions. The [lookup evaluator](../lookup/trial.py) follows the same assignment.

Write i = 16q + 4f + p. Each pair (fold f, phase index p) occurs exactly 32 times in the 512 training nights. Each forecast fit consequently uses 96 nights per phase and predicts 32 others per phase. The [scalar features](../chronology/predict.py) contain weather, initial temperature, a frost code and an order flag, with some entries suppressed by arm. They contain neither seed nor coordinates. A repeated phase across folds does not put that phase into the scalar regression.

The [network calibration](../materials/train.py) and [table calibration](../lookup/trial.py) use seeds 0–15. Seeds 100–103 lie outside both fits. Those four seeds already occur in the [material checks](../materials/check.py), so reusing them is not a fresh material test. All instances share a wave basis and the same analytic target family.

## What the current layout can identify

Each night has one assigned phase and one assigned coordinate set. Changing a weather order, action or material method within that night preserves both. Such a paired difference is meaningful at the assigned combination. The [lighting omission test](../sensitivity/Robustness.md) removes a different group of nights together with each phase and its coordinates. It cannot assign a reversal to any one of the three factors.

There are 512 occupied cells out of 512 × 4 × 4 possible night, phase and coordinate-set combinations. Even perfect balance across folds cannot identify the mean over those combinations for arbitrary responses. For example, a column indicating phase p in a design matrix equals the sum of the night indicators assigned to p. The corresponding coordinate-set column is identical. No fit to those cells alone separates their additive effects while retaining a free effect for each night.

## Scope of the assignment check

Check the existing code using indices and input metadata only. Observe both calibration designs up to but excluding target construction and optimization. Require identical calibration inputs and disjoint evaluation seeds. Trace phase and coordinate assignment at the renderer call boundaries without generating material responses. Check every branch against the analytic split above and compare the two renderer paths with the independent forecast audit. Reject inconsistent seed or coordinate assignments even when the counts remain balanced. Do not load weather histories, estimate new errors, train predictors or change any published rule. An assignment check does not establish accuracy or perceptual quality.
