# Can a mark return between quiet readings?

Yes. Suppose the hit-minus-miss height is exactly zero at seconds 0, 1 and 2. The constant zero response is compatible with all three readings. So is a triangular pulse from zero to 12 µm and back during the first second if the permitted rate is 24 µm/s. The second path crosses the illustrative 10 µm threshold. No scheduled sample is missing.

The [intermittent observation test](Gaps.md) asks what a missing scheduled reading could have said. The [rounding test](ResolutionMethods.md) asks what a stored reading can mean. Neither addresses every instant between scheduled times. Here we give a conditional test for a continuous scalar response. It does not change the original observed-loss rule.

## The largest possible hidden response

Let f be the signed response on the monitoring interval [a,c]. At each time tᵢ we have a closed interval [lᵢ,uᵢ] for f(tᵢ). The observations have no other constraints beyond a supplied rate bound K > 0,

    |f(s)−f(t)| ≤ K |s−t|.

Define

    L(t) = maxᵢ (lᵢ − K|t−tᵢ|),
    U(t) = minᵢ (uᵢ + K|t−tᵢ|).

The record is feasible exactly when lᵢ ≤ uⱼ + K|tᵢ−tⱼ| for every ordered pair. Necessity follows from the rate bound. For sufficiency, the inequalities imply U(tᵢ) ≥ lᵢ, while its own cone gives U(tᵢ) ≤ uᵢ. The pointwise minimum of these cones satisfies the rate bound. The same argument applies to L. Thus both bounding curves are admissible histories. The greatest possible magnitude at time t is exactly max(U(t),−L(t)). The two extrema need not come from the same history.

This uses classical [Lipschitz extension](https://doi.org/10.1090/S0002-9904-1934-05978-0). [Zabinsky, Smith and Kristinsdottir](https://public.websites.umich.edu/~rlsmith/Lipschitz3-20-01.pdf) studied upper and lower bounds and sampling for univariate Lipschitz functions. Our use concerns a threshold on a signed response, with an additional observation constrained to a specified quiet range.

## A test without a time grid

Let T be the resolution threshold, with equality counted as quiet. A single observation guarantees f(t) ≤ T wherever |t−tᵢ| ≤ (T−uᵢ)/K. A negative radius gives no interval. Take the union of these closed intervals for the upper test. Repeat with radii (T+lᵢ)/K for the lower test f(t) ≥ −T. Intersect the two unions to obtain exactly the times certified quiet. Different observations can provide the two sides of the certificate.

Call the remaining set V. If V is empty, every compatible history stays quiet on [a,c]. If it is nonempty, some admissible history exceeds the threshold at some time in V. A possible excursion does not mean it occurred. With only two observations, both exact zeros separated by a duration d, the sharp peak is Kd/2. At K = 20 µm/s and d = 1 s the peak just touches 10 µm.

## Where could one extra reading settle the question?

Suppose a new observation at s would establish f(s) ∈ [−b,b] for a fixed 0 ≤ b ≤ T. This is a conditional design question. The new reading might in fact fall outside that range. A repeated time is allowed if it supplies a separate constraint.

First ensure that a quiet reading at s is possible. The exact condition is

    L(s) ≤ b  and  U(s) ≥ −b.

This is the pairwise feasibility test for adding the interval. It excludes a vacuous guarantee obtained by contradicting the old data.

The new reading adds the same closed interval [s−r,s+r] to both quiet tests, with r = (T−b)/K. The new certified set is exactly the old certified set union this interval. Thus, if V is nonempty, the admissible locations for a decisive quiet reading are precisely the feasible s in [a,c] satisfying

    sup V − r ≤ s ≤ inf V + r.

If V is empty, any feasible reading preserves the existing guarantee. Equality matters. A single instant of sampling can be the only valid choice even with a continuous time axis.

For example, take exact zeros at 0 and 2 s, T = 10 µm and K = 20 µm/s. The uncertified times are (0.5,1.5). Only an exact zero at 1 s closes both gaps with one reading. Merely knowing that the new magnitude is at most 1 µm leaves gaps even at that midpoint. And for exact zero readings at 0, 1 and 2 s with K = 24 µm/s, one more exact zero cannot cover both possible excursions.

## Limits

The bound must apply to the signed difference at the same physical site throughout the interval. Separate bounds on the hit and miss levels can be added by the triangle inequality. The observed secant slopes alone give a lower bound on the required K. They cannot certify an upper bound. A new impact or abrupt change can invalidate the assumption. Nothing here establishes an appropriate rate for real ice, sand, vegetation or an engine trace.

Run `python contact/test_between.py` for the invented cases. No recorded contact data enter the test. The test enumerates six possible reading intervals at each of three times and three tolerances for the extra reading. Of 648 designs, 198 have incompatible original readings. For the remaining 450 designs it checks nine possible placements each against direct extrema of the piecewise linear envelopes. The integer boundaries and intervening half ticks cover every decision region of these examples.
