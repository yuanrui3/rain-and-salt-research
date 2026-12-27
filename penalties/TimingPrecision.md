# Rounding determined which example survived both schedules

One synthetic storm pair had a steadier and more accurate thickness contrast but less stable and less accurate shading when we increased a training penalty. This held under [every weighting of early and late errors](TimingIdentity.md) with eight-bit frost. **No pair passed that test with continuous frost on both sides of the comparison.** On the original pair both shading drifts switched direction when we removed rounding from the predictions.

## What survived across 164 storm pairs?

Each cell counts pairs passing with both neural and analytic prediction materials under both reference and predicted ice coverage. The analytic target comes from the same ten-second physical replay throughout. Only the frost precision varies. Coverage still uses its original codes. Equal gives the two errors equal weight. Every requires the same error direction at each schedule separately. Drift always compares both schedules.

| Prediction | Target | Equal | Every | Original example at equal | Original example at every |
|---|---|---:|---:|---:|---:|
| Byte | Byte | 5 | 1 | 1 | 1 |
| Byte | Continuous | 3 | 0 | 1 | 0 |
| Continuous | Byte | 4 | 1 | 0 | 0 |
| Continuous | Continuous | 4 | 0 | 0 | 0 |
| Both matched precision choices | Intersection | 2 | 0 | 0 | 0 |
| All four choices | Intersection | 1 | 0 | 0 | 0 |

The two rows with one example under every weighting refer to different storms. The mixed choices isolate changes to the score target from changes to the predictor. They do not recommend mismatching the two.

## What changed on the original example?

Each triplet compares the higher weight with the lower in this order — drift, late error, early error. L means lower and H higher. Each row holds separately for all four combinations of prediction material and coverage source.

| Prediction | Target | Thickness | Roughness | Normal |
|---|---|---|---|---|
| Byte | Byte | LLL | HHH | HHH |
| Byte | Continuous | LLL | HHL | HHH |
| Continuous | Byte | LLL | LHL | LHH |
| Continuous | Continuous | LLL | LHH | LHH |

Changing only the target made the early roughness error smaller under the higher weight. The average roughness error still increased. Changing only the prediction precision reduced both shading drifts under the higher weight. With continuous frost on both sides, the two shading contrasts were steadier yet less accurate at both schedules. The thickness comparison stayed fixed throughout. A [breakdown of squared drift](RoundingTerms.md) shows how the ranking reversed. On this example [the lower weight gave identical input bytes](RoundingCodes.md) across schedules.

The [design](TimingPrecisionPlan.md) followed the [equal-weight analysis](EncodingMembership.md). The [reader](timing_precision.py) checks its labels and matches the original example by input order and weather history. It validates drift and error directions against a separate 60-digit calculation on the same fields. Run `python -B penalties/test_timing_precision.py` for the [controls and tables](test_timing_precision.py). These are reused synthetic training cases. The results cannot establish a visible change or an optimal storage precision.
