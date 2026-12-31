# Six forecast times protect both noon and midnight

For an outing at noon, a change in the afternoon forecast should not change the predicted physical state at the shutter. A forecast packet available at departure can still violate this condition if a decoder uses the whole day to infer noon conditions.

In the [two-store model](Plan.md), keep the original readings at hours 0, 12 and 24. Among fixed schedules containing those readings, **six times are necessary and sufficient** to attain all three componentwise error limits at both noon and midnight while using only the prefix at noon. One schedule is **0, 4, 8, 12, 18, 24 hours**. This result concerns cubic net input in [0,1] mm/h with adversarial errors bounded by 0 < η < 1/2 mm/h per reading. Initial stores are exact and there is no independent total. See [protocol](ClockPlan.md).

## Lower bound

For horizon T in hours let L denote the response of one component to the input alone, in mm. Its kernel is the corresponding [pulse response](Noise.md) with remaining time T−t replacing 24−t. The soil kernel increases strictly in t and the groundwater kernel decreases strictly for both horizons. The release kernel is nonnegative. Constant inputs 1/2 ± η can produce identical reports of 1/2. Thus η L(1) is a lower bound on worst-case absolute error, with L(1) the response to a constant unit rate.

**Noon requires at least two interior morning readings.** Suppose there is at most one such reading, at hour 12a for 0 < a < 1. If there is none choose a = 1/2. In morning coordinates z = t/12 the cubic p = z(1−z)(z−a) vanishes at every available reading. It cannot have zero integral against both kernels. Indeed, relative to the symmetric positive weight z(1−z) on the open unit interval, weighting again by the soil kernel moves the mean strictly above 1/2. Groundwater moves it strictly below 1/2. This follows by pairing z and 1−z. The two means are precisely the two values of a that would make the corresponding integrals vanish.

Select one component with nonzero integral and choose the sign of p to make L(p) positive. Extend the same polynomial through the day. The perturbation v = η + b p with b = min(η,1/2−η)/4 is bounded by 1/2 in magnitude since |p| ≤ 4 for z in [0,2]. The two admissible inputs 1/2 ± v can give identical morning reports of 1/2. At least one component error must reach η L(1) + b L(p), strictly above its limit. The afternoon reports need not match because a noon decoder cannot use them.

**Midnight requires an interior afternoon reading.** In day coordinates y = t/24 take g = y(1−y)(2y−1). On the entire morning g ≤ 0, and g is zero at midnight. Without an interior afternoon observation, v = η + min(η,1/2−η) g has magnitude at most η at every sample and at most 1/2 everywhere. The same pair argument forces excess soil error because the late-weighted soil integral of g is strictly positive. This remains true with arbitrarily many morning readings.

These arguments apply to any deterministic decoder. Together with the three required times, they give six. In particular the five equally spaced readings sufficient for midnight fail for noon.

## Constructive upper bound

For each row integrate the four cardinal interpolation polynomials against that row's kernel. All retained weights are positive. Therefore each weighted estimate is exact without noise on cubics, and its worst-case error is at most η times the sum of the weights, exactly η L(1). Add the known initial response. The displayed weights are in hours, rounded for readability.

| Horizon | Component | Sample hours in order | Weights in order |
|---|---|---|---|
| 12 | Soil | 0, 4, 8, 12 | 1.20975924, 3.67926932, 4.27561984, 1.45291401 |
| 12 | Groundwater | 0, 4, 8, 12 | 0.28826344, 0.81621763, 0.22434272, 0.04692016 |
| 12 | Release | 0, 4, 8, 12 | 0.00197732, 0.00451305, 0.00003743, 0.00016583 |
| 24 | Soil | 0, 12, 18, 24 | 2.59876064, 11.28721287, 1.66887171, 3.33168312 |
| 24 | Groundwater | 0, 8, 12, 24 | 1.12577962, 2.07885813, 1.58266567, 0.27587786 |
| 24 | Release | 0, 8, 12, 24 | 0.01469853, 0.03330763, 0.00098701, 0.00129722 |

The [arithmetic check](check_clock.py) uses rational Taylor remainder bounds below 5 × 10⁻¹² hours per coefficient. An independent integration by parts verifies the four kernel moments numerically. With s the fraction of remaining time and a = T divided by the decay time, the integral of sᵏ exp(−as) from zero to one is (1−exp(−a))/a at k = 0 and (k times the previous integral − exp(−a))/a thereafter. The seven-time alternative adding 03:00 and 09:00 to the five equally spaced samples also works. It retains the earlier midnight rule and uses the corresponding half-day rule for noon.

The count is specific to two horizons, mandatory nodes, a cubic forcing model and separate absolute errors. These estimates need not describe one trajectory for a noisy packet. The result gives no guarantee at arbitrary intermediate times or for rainfall containing unobserved bursts.

## What this changes for the outing

For the [illustrative noon trip](Choice.md), late and early storage are approximately 88.939619 and 91.569162 mm. The noon soil response to a constant unit input is H = 48(1−exp(−1/4)) hours. The [decision check](ClockChoicePlan.md) gives limiting rate errors (90−late)/H ≈ 0.09987045 and (early−90)/H ≈ 0.14778928 mm/h. Late remains below threshold for errors strictly below its limit. Early still passes at equality.

At 0.09 mm/h both decisions survive every allowed error. With a common upward bias of 0.10 mm/h, late just crosses the threshold and both histories pass. The decoder chooses the trip on both forecast issues, forfeiting 1/4 mean payoff for equally frequent issues compared to the correct member decisions. This is an example of an adverse error, not an expected loss under random noise.

A decoder told that only these two histories are possible faces an easier problem. Relative to 1/2 the magnitudes at hours 4 and 8 are 5/27 and 4/27 mm/h with opposite signs between histories. The observation boxes first touch at η = 5/27, when all reports can be 1/2. Below that value the hour-four reading alone separates them. This prior knowledge is absent from the general cubic estimation problem.
