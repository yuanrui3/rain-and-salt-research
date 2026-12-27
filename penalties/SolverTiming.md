# The uncorrected solver did better on ice in the robust example

On one of 164 synthetic storm pairs, increasing a training penalty made the ice contrast steadier and more accurate while both shading contrasts became less steady and less accurate. This held for [every weighting of two schedules and four material configurations](TimingIdentity.md). **The uncorrected solver had lower thickness drift and lower thickness error at both schedules than either fitted correction on that same pair.** The proposed improvement over the solver therefore failed all three thickness tests. The [six directions in the fitted comparison](TimingPrecision.md) also depended on rounding the frost input.

## The same storm under three comparisons

Each triplet gives the first method relative to the second in this order — drift, late error, early error. L means lower, T tied within 10⁻⁹, H higher. Each row holds separately under reference and predicted coverage. The targets are fixed. The normal errors measure Euclidean distances between contrast vectors at registered sites.

| Comparison | Material | Thickness | Roughness | Normal |
|---|---|---|---|---|
| Higher vs lower | Neural | LLL | HHH | HHH |
| Higher vs lower | Analytic | LLL | HHH | HHH |
| Higher vs solver | Neural | HHH | HHH | HHL |
| Higher vs solver | Analytic | HHH | HHL | HHL |
| Lower vs solver | Neural | HHH | THH | TLL |
| Lower vs solver | Analytic | HHH | TLL | TLL |

The early normal error was lower for both fitted corrections than for the solver despite their larger thickness errors. With the higher weight, the late normal error was higher. The solver’s advantage in thickness cannot by itself decide the shading comparison.

## How often did all directions coincide?

Each column counts storms among 164. The first two columns require lower thickness drift and lower thickness contrast error. The final two also require higher roughness and normal drift and higher errors in both channels. Equal means that early and late get equal weight. Every requires the error directions at both endpoints. Drift always uses both schedules.

| Comparison | Ice equal | Ice every | All six equal | All six every |
|---|---:|---:|---:|---:|
| Higher vs lower | 36 | 20 | 5 | 1 |
| Higher vs solver | 2 | 2 | 0 | 0 |
| Lower vs solver | 2 | 2 | 0 | 0 |

These counts hold for each configuration separately and for their intersection within each comparison. They do not establish that the two fitted methods improved on the solver on the same two storms. Zero in the last two columns concerns the specified directions and weights. It does not rule out other combinations or other mixtures of the schedules.

Run `python -B penalties/test_solver_timing.py`. The [calculation](solver_timing.py) checks the [coverage replay](../coverage/Results.md) and independently recomputes the signs at 60 decimal digits from the same model outputs. The [controls](test_solver_timing.py) include a lower average error with a worse endpoint. This [retrospective check](SolverTimingPlan.md) selects an example from the original fitted comparison before comparing it with the solver. It cannot measure generalization or visibility.
