# Could a direction bit explain apparent recovery after traffic?

On three forest plots the [recorded surface volume](../traffic/README.md) sometimes rose after more passes. Alternating direction complicates interpretation. A model could keep one running damage value but render a different apparent volume depending on the direction of the most recent pass. How much of the discrepancy with a one-way process survives that allowance?

This is a retrospective check on observations, motivated by the already inspected odd and even subsets. It tests a restriction on a scalar model. The bit selects one of two constant offsets. It cannot represent arbitrary direction-dependent updates. There is no intervention reversing the pass order.

## Input and comparisons

Use only the [existing transcription](../traffic/volumes.csv) of Ferenčík et al. (2022), [Forests 13, 976](https://www.mdpi.com/1999-4907/13/7/976), Table 9, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The methods identify odd passes as forward and uphill and even passes as backward and downhill. See the [data credit and conversions](../traffic/README.md#attribution). Keep each plot separate. Retain the missing HSM reconstruction at 35. Never interpolate a missing volume or treat a change in volume as lost mass.

Use all recorded positive pass numbers as the primary schedule. The untrafficked plot has no last direction. As a sensitivity check include baseline with no offset, thereby tying its reference to that of even passes. Use the same two error conventions as before, printed values and half a unit of the last printed decimal per value. Convert to litres. The latter convention is primary. Rounding bounds do not model measurement uncertainty.

Let x(t) be the underlying volume and p(t) equal 1 after an odd pass and 0 otherwise. For each schedule and precision convention test both nonincreasing x and nonincreasing convex x using actual pass spacing. Compute the smallest additional uniform error δ in litres for three alternatives.

* **Pooled** uses x(t) for all observations.
* **Direction** uses x(t) + b p(t) with one arbitrary signed constant b per plot. One difference suffices because x has a free level.
* **Split** fits independent curves to the two parity subsets. Take the larger of the two errors. This is a lower bound for direction because restricting a shape-constrained curve to either subset preserves its shape and a constant shift does too.

The primary question is whether the direction model requires strictly more error than split for any plot under the nonincreasing convex rule on the rounded positive-pass schedule. Report that gap and pooled minus direction for every combination, including zeros, together with the full interval of optimal offsets. No ranking of plots, prediction of unseen passes, significance calculation or interpretation of b as an estimate of soil motion. Earlier fits of separate subsets are known.

## Exact solution and checks

Subtract b p(t) from both endpoints of every observation interval and apply the [pair and chord bounds](../traffic/Plan.md). Include zero. Each bound is an affine function of b. Minimize their maximum. Equivalently, for a proposed δ, each positive slope bounds b from above, each negative slope bounds it from below, and each zero slope bounds δ directly. Combining every lower and upper restriction gives the exact minimal δ. Report witnesses giving a lower bound and construct a feasible curve at both offset endpoints using the independent running minimum or convex hull. Denote unbounded endpoints explicitly on synthetic cases. Both signs of slope must occur for every field schedule.

Independently minimize by checking crossings of the affine pieces and zero offset. Require agreement on the exact optimum and the interval of minimizers. Verify split ≤ direction ≤ pooled, exact recovery of the earlier pooled and parity results when baseline is included, and that adding a common constant to every odd reading translates optimal offsets without changing direction or split errors. Use exact fractions. Test no alternation, parity reversal on positive passes, ties, unequal spacing, nonzero rounding widths, a synthetic strict gap and a fully explained rise. Prove and test before computing field offsets. Stop interpretation on disagreement.

## A four-pass check

The synthetic volumes (1,2,1,1) at passes 1 through 4 separate two effects. The odd and even subsequences each fit both rules exactly. An odd offset b = −1 yields the nonincreasing underlying sequence (2,2,2,1), so direction alone can explain the first rise under this rule.

Convexity changes the answer. The chords through passes 1 and 4, evaluated at 2 and 3, respectively require δ ≥ 1/2 + b/3 and δ ≥ −b/3. The best possible common allowance is at least 1/4. With b = −3/4, the line (2,7/4,3/2,5/4) meets it exactly. This example was selected by enumerating small integers to demonstrate a possible strict gap. It does not predict how often it occurs.

For the general calculation let each affine bound take the form A + B b. At a given δ, one positive slope B and one negative slope D with intercept C impose

    (δ−C)/D ≤ b ≤ (δ−A)/B.

They are compatible exactly when δ ≥ (B C − D A)/(B−D). Include every such pair and every zero-slope intercept, including zero. These conditions suffice because the largest lower endpoint then lies below or at the smallest upper endpoint. The proof uses the earlier fixed-offset pair and chord characterization, whose sufficiency follows from the feasible lower hull. If all slopes have the same weak sign, one or both interval endpoints may be unbounded.
