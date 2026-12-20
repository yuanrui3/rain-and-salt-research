# Pairing the schedules of two weather histories

[Results and figure](Results.md) · [Every score and switch witness](results.txt). The weight that gave the smaller thickness response error changed when we let the two histories update independently. The coarse solver retained its lead over the higher weight across every subset of timing switches.

The two pond histories reach the same physical time after the same number of updates. The [original test](../penalties/README.md) compared the histories when both used the early checkpoint and again when both used the late one. That comparison can cancel an error shared by both histories. The [follow-up plan](Plan.md) varies which predictions are compared while preserving how often each endpoint appears.

## Original input recovery

[inputs.py](inputs.py) records the actual outputs of the original scoring calls. It runs the released four-fold study on its original 164 synthetic training pairs, checks the archived report, and repeats the [solver and shader input audit](../penalties/Inputs.md). The original cross-fitting checks still run. Only the original schedule pairings enter this verification.

We independently recomputed four errors at each of the two checkpoints and their equally weighted average. All **108** comparisons with the original printed values passed at absolute tolerance 5.01 × 10⁻¹². Nine methods × four metrics × three summaries gives 108 checks on the same 164 storms. No additional storm is an observation here.

The [synthetic tests](test_inputs.py) use an uneven spatial error and two equal and opposite three-component errors. Averaging those vectors before computing their lengths would wrongly give zero. Separate fault cases include swapping both checkpoints, altering only the second thickness prediction, omitting sites and changing a printed score. Reproducing the original average alone would miss the swap.

## Data layout for scoring

Call `predictions, references = inputs.load()` from this directory with Python assertions enabled. Arrays are read-only double precision. `predictions[method][metric]` has axes **storm, cell, site, component**. The four cells are wet early, dry early, wet late, dry late. `references[metric]` has two cells, wet and dry, and the same storm and site axes.

| Metric | Sites | Components | Reference and units |
|---|---:|---:|---|
| `ice_order` | 1 | 1 | Ten-second thickness, mm |
| `order_2s` | 1 | 1 | Two-second thickness, mm. Both thickness metrics use identical predictions. |
| `rough_order` | 16 | 1 | Analytic roughness at the ten-second state, dimensionless |
| `normal_order` | 16 | 3 | Analytic unit vector at the ten-second state, Cartesian components |

The methods are `coarse`, `step60`, `limit`, `endpoint`, `history`, `schedule`, `both`, `main` and `scaled`. The aligned time controls are `step60` and `limit`. The neural material receives the same branch-specific coverage as in the original comparison.

The [budget calculation](budget.py) already handles exact selection for a bounded number of switches. For two sequences of signed **per-storm differences** in matched and opposite scores, `crossing(first, second)` returns the initial sign, first loss indices and first strict reversal indices. Convert the individual method means to exact fractions before subtraction. The two index lists can differ. `None` means that the crossing is unreachable or that the original comparison was tied. The direct check of each witness still requires the original four cell errors.

## Reproduce the input checks

From the repository root run

```sh
python -B schedule-pairs/test_budget.py
python -B schedule-pairs/test_inputs.py
python -B schedule-pairs/inputs.py
```

The preflight establishes consistency with the released inputs and original scoring convention. It cannot establish the outcome of the opposite or independent comparison.
