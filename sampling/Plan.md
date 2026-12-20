# Would a single randomly chosen light preserve the comparison?

The [scope study](../display/Scope.md) had access to the errors when it chose a light. It found one direction per night could reverse the forecast ranking, although a single shared direction could not. Here we ask how often a **random assignment independent of the errors** could fail to preserve the direction of the gap. This is a calculation on existing predictions. No new empirical sample or random draws are needed.

## Estimand and unit of randomization

Use the 24 [scope comparisons](../display/Sharing.md), the original 512 synthetic training nights, both replay steps, all four branches and 64 fixed sites. No new fits. Each night gets one light per light group for all branches, sites, state sources, materials, steps and reference. Draw uniformly from the eight in-plane lights or the four outside lights. Choices for the two groups are independent. Compare three ways to share draws.

1. Draw once for the entire study in each light group.
2. Draw independently for the four existing forecast folds, each containing 128 nights. Retain the original membership `(night // 4) % 4`.
3. Draw independently for each night.

The estimand is the difference between methods in mean absolute interaction error averaged over separate lights. This is a randomized measurement of a finite average, distinct from blending intensities before scoring. The study retains all light predictions to evaluate the proposed sampling procedure. It provides no measured speedup. See the [rendering discussion of estimator efficiency](https://www.pbr-book.org/4ed/Monte_Carlo_Integration/Improving_Efficiency).

## Distribution conditional on the fixed responses

For block b and direction j let dᵦⱼ be the mean signed score gap across all sites and nights in the block. Use the same subtraction order as the scope study. Within each of the three schemes there are B equal blocks. The estimate is B⁻¹ Σᵦ dᵦ,Jᵦ. Its expectation is the uniform full-light gap μ. Its variance is B⁻² times the sum of within-block population variances over directions. This uses independence of the randomized light assignments. It does not assume the nights are independent.

Use ε = 10⁻¹⁰. A raw tie |μ| ≤ ε is unranked and must be reported separately. Otherwise write xᵦⱼ = sign(μ) dᵦⱼ. Failure means the sampled mean of x is ≤ ε, including ties. A strict reversal means the mean is below −ε. Enumerate all assignments for B = 1 and 4, reporting exact counts of failures, strict reversals and ties and the total assignments. For B = 512 report a bound on failure, never a point estimate.

## Bound for every scheme

If the mean of the block minima is strictly greater than ε, failure is impossible. Otherwise apply the standard [Chernoff bound](https://doi.org/10.1214/aoms/1177729330). With z = x / max|x| and e = ε / max|x|, Markov's inequality on exp(−t Σ z) gives the following upper bound on log failure probability for each t ≥ 0.

    B t e + Σᵦ log(meanⱼ exp(−t zᵦⱼ))

Use the minimum over t = 0 and 2^(k/4) for integer k from −80 through 64. Use a shifted log sum and report the result in base ten. Distinguish impossible events from finite log bounds even if exponentiating underflows. This finite grid need not be optimal. Do not change it in response to results. Use numerical comparisons, without claiming interval arithmetic guarantees.

For each cell report μ, standard deviation over assignments for each scheme, exact counts when available and the log upper bounds. Sum probability bounds within each family of 12 comparisons, capped at one, without assuming independence across comparisons. Report whether this union bound falls strictly below 0.05 under each scheme. A larger upper bound leaves the family guarantee unresolved. Also report the exact family probability for one and four draws per light group by taking the union over the **same** assignments within each group and combining the two independent groups. Do not treat a low failure risk as a guarantee of accurate magnitudes or transfer to future storms.

## Checks fixed before scoring

Recover the 24 raw gaps and global and nightly pure extrema in the scope report within 10⁻¹⁰. Independently check the variance by averaging squared pairwise differences over directions and dividing by two. Compare expectation, variance and the failure bounds against exhaustive enumeration for one and four draws. For 512 draws independently recalculate the log bound at the selected t using scalar summation. Use 10⁻¹⁰ absolute tolerance for scores and moments, 10⁻⁸ absolute plus 10⁻¹² relative for log bounds. Verify fixtures with a raw tie, exactly zero variance, a tie counted as a failure, a rare reversal and perfectly overlapping comparison failures. Stop interpretation on disagreement. Preserve all negative and inconclusive cases.
