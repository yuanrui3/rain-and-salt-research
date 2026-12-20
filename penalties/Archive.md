# Checking tail comparisons from pooled scores alone

The [tail rankings](TailResults.md) are already known. This is an independent arithmetic check, using no fitted parameters. From the repository root run `python -B penalties/archive.py` with the Python standard library. The only data needed are [the omission scores](../deletion/scores.txt). The printed ranges refer to the number k of worst pairs averaged, separately within each fit.

## Result

The [short report](archive.txt) certifies **818 of 820 directions** using just those columns and the stated tolerance. Each row lists the field, first and last k inclusive, and direction. Positive means more drift with the higher interaction weight.

| Field | More drift | Less drift | Unresolved |
|---|---|---|---|
| Thickness | 1 | 2–164 | None |
| Roughness, eight-bit frost | 9–164 | 2–8 | 1 |
| Normal, eight-bit frost | 2–164 | None | 1 |
| Roughness, continuous frost | 1–164 | None | None |
| Normal, continuous frost | 1–164 | None | None |

The two unresolved maxima tie in the original replay. This matters for the [convex loss argument](Tails.md). These aggregate scores alone suffice to recover the two reversals and to establish the ordering for both continuous channels. For the eight-bit normal, the argument also needs the exact tie at k = 1 from the original magnitudes.

The [invented cases](test_archive.py) check integer rounding and enumerate all corners of small boxes. The [full check](verify_archive.py) uses the original predictions to verify 10 pooled and 1,640 omitted RMS intervals, then checks the 820 derived intervals and every certified direction. Both checks run in the [CPU reproduction](../reproduce.py).

## What the archive determines

For one channel and one fit, let xᵢ be a nonnegative drift magnitude. Let R be its root mean square over n pairs and R₋ᵢ the RMS when we remove just pair i **without retraining**. Subtracting sums of squares gives

    xᵢ² = n R² − (n − 1) R₋ᵢ².

Use only the all and fixed RMS columns of both and main. The full columns refer to refitting and cannot be substituted. For each printed RMS assume its mathematical value lies within 10⁻¹², the [agreement tolerance](Tails.md), clipping the lower endpoint at zero. The full replay checks this assumption by comparing exact sums of squared binary magnitudes against the squared interval endpoints. A difference between two rounded floating-point estimates alone would not prove the assumption.

Take the smallest pooled RMS and largest omission RMS for the lower bound, and vice versa for the upper bound. Intersect the resulting interval with the nonnegative line. Reject an empty intersection. Convert decimal data exactly to multiples of 10⁻³⁰ and round square roots outward with integer arithmetic.

Sort lower endpoints and upper endpoints separately. Each sum of the k largest entries is monotone in each input because it is the largest sum over all subsets of size k. Subtract the upper sum for main from the lower sum for both for the lower gap bound. Exchange endpoints for the upper bound. No shared ranking is necessary.

## Audit rule

Use all five channels and all 164 prefix lengths. Certify positive if the lower gap divided by k exceeds 10⁻⁹ and negative if the upper average is below −10⁻⁹. Call a singleton zero an exact tie. Otherwise leave the direction unresolved. Check every interval against the exact replay and every certified label against the [reported ranking](tail_scores.txt). Stop on any contradiction. Test outward rounding, impossible inputs, permutations, ties, near-zero gaps and independent enumeration on invented vectors before running on the scores.

The bounds ignore dependencies between omissions, so unresolved means the check is inconclusive. It does not imply that an alternative ranking is attainable. This is a consistency test on previously analyzed synthetic training data. It cannot validate the simulator or measure visual quality.
