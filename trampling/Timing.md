# Can one visit stand in for a season of foot traffic?

**One equivalent visit can match one recovering surface signal and miss another, even with the correct number of passes.** In a constructed example, concentrating five passes at the best possible time still leaves at least 0.04835 absolute error in one of two normalized responses. Splitting the numerical clock while keeping those passes at their original times produces no error.

## Why distinguish the clocks?

[Rusterholz, Weisskopf-Kissling and Baur (2021)](https://doi.org/10.1111/avsc.12604) studied vegetation in three Swiss beech forests. Their [Dryad description](https://doi.org/10.5061/dryad.vt4b8gtsg) contrasts one day of trampling with five days at four-week intervals and describes follow-up after one and two years. Those are different interventions. In a time-skip test the player performs the same actions at the same times under both numerical schedules.

The [published methods summary](https://onlinelibrary.wiley.com/doi/abs/10.1111/avsc.12604) describes vegetation measurements. We could not verify the individual lane assignments, exact pass counts and observation dates from the accessible descriptions. The four intervals span 112 days. If one-day use coincided with the first visit, time since the last pass would differ at a common assessment. If it coincided with the last visit, time since the first pass would differ. We do not assign either calendar to the study. We used no measured outcomes, and the example below neither estimates vegetation recovery nor models the particular forests.

## An exactly solvable example

Consider two loss fractions that start at zero. They might stand for changes in structure and colour in a simulator. Each pass affects a fixed fraction 1 − p of what remains unaffected, with 0 < p < 1. If the loss before a pass is L, the loss immediately after is

    L′ = p L + (1 − p).

Between events, multiply the first loss by a retention r in (0,1] and the second by r². Retention may change from one interval to the next. Splitting an interval into pieces whose retentions multiply to r preserves both endpoints exactly. This is a test fixture. Both signals share the same response to contact by construction.

Take p = 1/2. Use one pass at each of five equally spaced visits, with r = 1/2 per interval. Read immediately after the fifth visit. Compare with moving all five passes to the start or the end. Both alternatives preserve the total number of passes.

| Five passes | First loss | Second loss | First normalized | Second normalized |
|---|---:|---:|---:|---:|
| All at the start | 31/512 | 31/8192 | 1/16 | 1/256 |
| One per visit | 341/512 | 4681/8192 | 11/16 | 151/256 |
| All at the end | 31/32 | 31/32 | 1 | 1 |

Each normalized value divides by the immediate loss from five consecutive passes, 31/32. Repeated visits give a larger residual than a single early batch and a smaller one than a single late batch. The choice of the one-day treatment date alone changes the sign of this comparison.

## Why no intermediate time works

Let zᵢ be the product of all first-channel retentions from pass i to assessment. Unrolling n passes gives the normalized responses

    a = Σ wᵢ zᵢ,       b = Σ wᵢ zᵢ²,
    wᵢ = (1 − p) p^(n−i) / (1 − pⁿ),       i = 1, …, n.

Each later pass multiplies an earlier contribution by p. These weights are positive and sum to one. Thus b − a² is the weighted variance of the zᵢ. Putting all passes at one time gives (x, x²) for some remaining retention x. It matches both channels exactly only if all zᵢ agree. For instance, no recovery between visits gives a tie even if the dates differ.

For the spaced example, b − a² = 15/128. Matching the first loss exactly would underestimate the second by that amount on its normalized scale. To give the single batch every advantage, allow any x in [0,1]. The minimum of max(|x − a|, |x² − b|) occurs between a and √b. Outside this range moving toward it weakly improves both errors. Inside it the first error increases and the second decreases, so the optimum solves x² + x = a + b. The [exact bracket](visits.txt) puts the minimum between 0.048357495 and 0.048357496. Restricting the batch to actual visit dates cannot improve this bound.

A simulator can keep both loss fractions and update them as events arrive. It need not store the full trail history. The failure applies to replacing a sequence with a single time and a fixed pass count under this response law. It does not rule out a richer summary, different dynamics or a learned approximation. A [two-site counterexample](Patch.md) shows why measuring these two signals only as patch averages can hide their different histories.

## Reproduce

Run `python -B trampling/visits.py` for the [rational calculation](visits.py) and `python -B trampling/test_visits.py` for the [independent checks](test_visits.py). Across 3,726 constructed histories, direct event replay agreed exactly with the weighted moments, including repeated passes and intervals with no recovery. The check subdivided every interval, verified early and late bounds and compared rational bisection with the quadratic solution. The count refers to software checks on invented inputs.
