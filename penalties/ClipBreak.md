# Four deletions can reverse the result at gain 60. Five are necessary at gain 64.

No [single weather pair](ClipDelete.md) decided the contrast error ranking at gains 60 through 64. We extended the same scoring check to joint deletions. We kept every model and prediction fixed and removed whole weather pairs from both methods.

**Four pairs are necessary and sufficient to reverse the ranking somewhere in this range. Five are necessary and sufficient to reverse it throughout.** Both statements also hold if a tie is enough. The second statement follows from the two endpoint tests and a uniform check of the five-pair example.

| Gain | Minimum deletions at that gain | Removed pair IDs | Higher minus lower mean squared contrast error |
|---|---:|---|---:|
| 60 | 4 | 94, 120, 84, 91 | −2.10511 × 10⁻¹⁰ |
| 64 | 5 | 94, 120, 84, 86, 91 | −1.95412 × 10⁻¹⁰ |

The examples remove the largest contributions at each endpoint. IDs start at zero. Each retained pair contributes 256 cells. A negative difference favors the higher penalty. These are squared signal units, with the denominator adjusted for the number of retained pairs.

## Checking intermediate gains

Each pair contributes the difference of two sums of squared errors. At a fixed gain the best k deletions for decreasing the total remove its k largest contributions. Between successive clipping thresholds these contributions are quadratic in reciprocal gain. Their order can change within an interval.

To rule out any three deletions, we minimized the full sum on each interval. We then subtracted the three largest individual maxima, replacing any negative maxima by zero. This is conservative because those maxima may occur at different gains. Across the 628 intervals the resulting lower bound on the remaining **sum** was 5.83783 × 10⁻⁶, strictly positive.

For the four-pair example the remaining mean squared difference ranged from −2.10511 × 10⁻¹⁰ to +1.63010 × 10⁻¹⁰. For the five-pair example it ranged from −5.51159 × 10⁻¹⁰ to −1.75288 × 10⁻¹⁰. The second example therefore works everywhere. No four deletions can do so because even the best four at gain 64 fall short.

[Plan](ClipBreakPlan.md) · [Calculation](clip_break.py) · [Output](clip-break.txt). Run `python -B penalties/clip_break.py`. We checked exact stationary values and boundaries conditional on the computed signals and independently summed the remaining errors at each reported extremum.

These deletions were selected to damage a specific ranking. They give no probability of a reversal under random sampling and no estimate of the effect of retraining.

[Endpoint uncertainty](ClipPerturb.md) tests a different failure mode by keeping every pair and perturbing the signals.

An [independent sign check](test_clip_bernstein.py) avoids locating stationary points. On each interval let p and q be a cell’s contrast errors at its two endpoints. At fractional position t, its square is a weighted sum of p², pq and q² with weights (1−t)², 2t(1−t) and t². They are nonnegative and sum to one. For each of the three coefficients separately, removing the three largest positive contributions still left a positive sum. Removing the specified five pairs made all three sums negative on every interval. Direct endpoint sums also verify the minimum deletion counts at gains 60 and 64.
