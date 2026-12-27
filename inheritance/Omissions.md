# Could a handful of storms explain the advantage?

**Even if we remove any 20 of the 164 storm pairs, refining the weather before the skip still beats both alternatives on average.** This holds separately for both schedules and all three fine references at the hourly coarse setting. It therefore holds for the equal-weight schedule average with the same pairs omitted. With a one-minute coarse step the corresponding guarantee covers 14 pairs.

The size of the remaining advantage matters. With hourly coarse steps, removing any ten pairs still leaves more than 4.59 µm of mean improvement against each alternative. After twenty removals the common lower bound drops to just 0.032 µm. These conservative floors illustrate the bound after inspecting the omission counts. They do not measure the actual worst subset or establish a visible difference.

This [retrospective check](OmissionPlan.md) uses the [existing summaries](results.txt) of absolute errors in the wet-first minus dry-first thickness contrast. Most pairs tied when comparing the two repairs. At the hourly setting, each schedule and reference had 51 strict wins for the earlier repair, one loss and 112 ties. Could just five of those 51 wins account for half the total advantage on strict wins? **At most 46.59%** can come from any five. The one-minute control has a weaker bound of 53.76%, so the same question remains open there.

## Bounds by schedule

Savings compare the earlier repair with doing neither repair. Advantage compares it with repairing the skipped interval alone. Each triple gives a lower mean in µm, upper mean square in µm² and certified number of whole pairs removable. E is a lower bound on the reciprocal sum of squared shares among strict wins. The last two columns bound the top one and five shares of their total advantage. All displayed bounds round outward. Counts use unrounded fractions.

| Fine / coarse in seconds | Timing | Savings m | b | k | Advantage m | b | k | E | Top one % | Top five % |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 / 3600 | early | 14.434 | 1687 | 20 | 14.508 | 1700 | 20 | 20.31 | 19.01 | 46.36 |
| 10 / 3600 | late | 14.425 | 1698 | 20 | 14.447 | 1697 | 20 | 20.17 | 19.10 | 46.56 |
| 2 / 3600 | early | 14.460 | 1694 | 20 | 14.536 | 1708 | 20 | 20.29 | 19.02 | 46.38 |
| 2 / 3600 | late | 14.452 | 1706 | 20 | 14.474 | 1705 | 20 | 20.16 | 19.11 | 46.59 |
| continuous / 3600 | early | 14.467 | 1696 | 20 | 14.542 | 1710 | 20 | 20.29 | 19.02 | 46.39 |
| continuous / 3600 | late | 14.459 | 1708 | 20 | 14.481 | 1707 | 20 | 20.15 | 19.12 | 46.59 |
| 10 / 60 | early | 0.201 | 0.461 | 14 | 0.211 | 0.460 | 15 | 15.98 | 22.43 | 53.76 |
| 10 / 60 | late | 0.201 | 0.461 | 14 | 0.211 | 0.460 | 15 | 15.98 | 22.43 | 53.76 |

The [exact rows](omissions.txt) use mm and mm². Zero fine step denotes the continuous reference. Stress 0 allows half a final printed unit on every input moment or mean. Stress 1 also allows 10⁻¹¹ plus 10⁻⁹ times the absolute printed value in its own units, keeping counts fixed. The table uses stress 1. Both allowances yield the same omission counts. Neither models uncertainty in the physical process.

## Why the bounds work

Write P, S and C for signed errors under CF, FC and CC, respectively. Let A be C for savings or P for advantage. Thickness here is a scalar at a single site. Each pair contributes d = |A| − |S|. Angle brackets denote averages over n pairs.

* Subtract the upper mean of |S| from the lower mean of |A| to get m ≤ ⟨d⟩. Since ⟨|AS|⟩ ≥ |⟨AS⟩|, an upper bound b on ⟨d²⟩ follows by adding the two upper second moments and subtracting the least possible absolute value of 2⟨AS⟩. For C = P + S + I, sum all six signed accounting terms to recover ⟨C²⟩. Use 2⟨CS⟩ = 2⟨PS⟩ + 2⟨S²⟩ + 2⟨IS⟩. The interval calculations allow either sign.
* For positive m, variance is at most b − m². Apply Cauchy–Schwarz to centered d and the centered indicator of retaining n − k pairs. The retained mean is at least m − √[k(b − m²)/(n − k)]. Compare strictly with τ = 10⁻⁹ mm. Equivalently, if that mean fell to τ or below, the sum of squares would have to reach at least (n − k)τ² + [nm − (n − k)τ]²/k for k > 0 and m > τ. Equal values within each group minimize this cost.
* For advantage, let W, L and T count wins, losses and ties. Strict winners sum to at least H = nm + (L − T)τ because each tie lies in [−τ,τ] and each loss is below −τ. Their squared values sum to at most Q = nb − Lτ². Here H is positive. Thus the reciprocal sum of squared winner shares is at least E = H²/Q.
* If the largest j winners account for fraction u, squared shares sum to at least u²/j + (1 − u)²/(W − j). This cannot exceed 1/E. The upper root is j/W + √[j(W − j)(1/E − 1/W)/W]. These shares exclude losses and ties.

The certificate can run out before the comparison reverses. We cannot identify which pairs won across schedules or infer how often this result would hold on unseen storms. E describes concentration within a fixed synthetic sample. It gives no statistical independence guarantee.

## Reproduction

From the repository root, run `python -B inheritance/test_omissions.py` for exhaustive subset checks on invented arrays. Run `python -B inheritance/omissions.py` to regenerate the rational rows from the saved scores. Run `python -B inheritance/check_omissions.py` for independent decimal checks of all omission counts, concentration limits and displayed bounds. No additional simulator calls enter this analysis.
