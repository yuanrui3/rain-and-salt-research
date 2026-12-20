# Can we rule out a small nightly reversal risk?

The [random light study](../sampling/README.md) bounded the probability of a forecast failure under independent nightly draws. Its upper bound on a material failure was 1. The gap, variance, upper bounds and both smaller enumeration studies are known. This follow-up uses higher moments of the same fixed responses to ask whether a **strict material reversal** must occur with probability above 5% under that design. This is a retrospective diagnostic. It adds no independent test data.

## Target and decision

Use all 24 comparisons in the [original design](../sampling/Plan.md), with unchanged assignments and ε = 10⁻¹⁰. Keep separate families for the 12 forecast and 12 material comparisons. Within each light group all comparisons share the assignments. The two groups draw independently. Use one and four draws as checks against enumeration. Use the 512-draw design for the question above.

For each family and design report a lower bound on the probability of at least one strict reversal. If the nightly material lower bound exceeds 0.05, the design cannot give a 95% guarantee that all material rankings are preserved. Otherwise leave the question open. Report all rows, including zero bounds. Do not infer point probabilities, perceived differences, speed or performance on other nights.

## A fixed polynomial and a lower bound

Let D be the sampled gap oriented by the sign of the full gap so that m = E[D] > ε. The unknown event is D < −ε. Exclude unranked full gaps and report them separately. With zero variance the event is impossible. For positive standard deviation s write X = (D − m)/s and h = (−ε − m)/s. Fix the polynomial

    Y = (h − X)(X − 1)².

Since h is negative, Y is positive precisely on X < h. This handles a tie at the threshold without counting it as a strict reversal. If E[Y] ≤ 0 use the lower bound zero. Otherwise

    E[Y] ≤ E[Y 1{X<h}] ≤ sqrt(E[Y²] P(X<h)),

by sign and Cauchy–Schwarz. The lower bound is E[Y]² / E[Y²]. Use zero if the denominator vanishes. Keep the double root at +1 in every comparison. No optimization or root selection from the results. This is an elementary moment bound. For the broader problem of optimal probability bounds from moments see [Bertsimas and Popescu (2005)](https://doi.org/10.1137/S1052623401399903).

Within each light group use the maximum of the six individual lower bounds on reversal as a lower bound for their union. For the two independent groups combine these as L₁ + L₂ − L₁L₂. Compare this with the [earlier upper bound](../sampling/results.txt), which also counted ties. Do not multiply success probabilities across the six dependent comparisons.

## Verification before interpretation

1. Recover gaps and assignment standard deviations from the first study. Center each block at its own direction mean. Divide its centered, oriented contributions by the block count and s. Compute the first six moments of the sum by binomial expansion while adding independent blocks. Evaluate the cubic and its square with those moments.
2. Independently reconstruct the blocks by angular shading. Sum cumulants through order six and recover the central moments. Recheck the polynomial with a separately expanded formula. Require absolute agreement to 10⁻¹⁰ for gaps, standard deviations and probabilities, and 10⁻⁸ absolute plus 10⁻¹⁰ relative for standardized moments and polynomial expectations.
3. For one and four draws also enumerate assignments directly, compare moments and confirm each individual and family lower bound is no higher than the exact strict reversal fraction. For every design require consistency with the earlier upper bounds. Include tests for an exact threshold tie, a distribution with zero variance, a skewed discrete distribution, a change of sign and overlapping events.
4. Stop interpretation on disagreement. Treat the calculations as numerical, without interval certification. No new forecasts, model choices, storm groups or camera data.

## Arithmetic check on toy distributions

[This exact check](witness.py) tests the inequality on every uniform multiset of one through eight integers drawn from −4 through 4 at cutoffs −3, −2 and −1. No normalization is needed for the sign argument. All 72,927 rational checks passed. Of these, 28,779 gave a positive lower bound and 720 attained equality at a positive probability. These counts describe only the fixtures. They do not use a single study score.
