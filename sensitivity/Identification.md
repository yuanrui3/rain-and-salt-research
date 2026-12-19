# Could a site identification error erase the apparent advantage?

## Scope and question

In the [lighting comparison](Lighting.md) the two material models were close, while adding four arrival bits made a larger difference. We know those results and the [single omission analysis](Robustness.md). This follow-up is exploratory. Fix the misassignment rules before measuring their effects. The published site IDs are known and remain the primary comparison. No changes to the models, lights, data split or earlier conclusions.

We ask how the **difference in error** moves if a reference export loses track of which probe is which. This uses the [common assignment principle](../observability/Shared.md) with disjoint pairs. It is not a model of camera pose, physical displacement or sensor noise. It tests uncertainty in matching an entire reference trace to a forecast site, assuming the reference itself is internally aligned.

## Inputs and comparisons

Reuse [transfer.py](transfer.py) and its [design](Transfer.md). Use all 512 synthetic training nights, their four fixed phases, all 64 sites per phase and all 12 lamps. No evaluation nights. Use the previous two and ten second references, each with its own forecasts. Form the signed weather-by-action interaction from all four shaded endpoints before taking errors. Keep separate the in-plane and outside groups of eight and four lamps. For each step and group report the following six differences in mean absolute interaction error, first minus second.

- Neural minus table with replay states, WeatherFlag states and Combined states, respectively.
- Combined minus WeatherFlag with analytic, table and neural materials, respectively.

Use the original equal weights over sites, directions and nights. A negative difference favours the first method. Verify each unswapped mean against both original errors in [transfer.txt](transfer.txt) to 1e-10. Apply the same absolute tolerance to classify negative, tied and positive differences. Compute all extrema before applying this tolerance.

## A fixed mapping per surface phase

Generate the four coordinate arrays with [the original generator](../coupled/run.py). Each probe selects its closest other probe in ordinary Euclidean UV distance without wrapping. Break exact ties by smaller probe index. Keep a pair only when the two select each other. Check disjointness and report counts, nearest and farthest retained distances by phase. These pairs use only the coordinates.

Allow each retained pair to exchange the two **reference** traces or remain in place. All other probes keep their IDs. A trace contains all four endpoints and every lamp. For a given phase the same exchange must persist across all 128 nights, both methods, both actions, both orders and all lamps. Optimize each reported comparison separately. Do not interpret extrema in different rows as necessarily coming from the same assignment.

## Bounds and controls

For each pair sum its change in the paired loss over the affected sites and all associated nights and directions. Divide by the total number of scalar observations in the cell. Because the pairs are disjoint, adding all negative increments to the original mean gives the exact minimum, and adding all positive increments gives the exact maximum. Report both endpoints and whether the original strict sign holds throughout. Also report the least number of phase-specific pair exchanges needed to erase a strict preference, counting a tie as erasure. For a negative starting difference accumulate positive increments from largest to smallest until the lower tie boundary is reached from below (difference ≥ −1e−10). Use the symmetric rule for a positive start. Report zero for an initial tie and unavailable if erasure is impossible. Sorting is exact because, at a fixed count, the largest increments give the largest attainable sum.

As a relaxation allow each night to choose its own exchanges, still common to both methods and all lamps and branches on that night. Report the range and check it contains the fixed-map range. This relaxation can describe a different instrument error. It cannot diagnose what actually happened.

## Independent checks

Rebuild the nearest pairs by scalar search. Check that exchanging all traces leaves the per-night, per-lamp mean signed reference interaction unchanged. Directly reindex the target for the fixed-map minimizing and maximizing witnesses and recompute both losses. Independently check the erasure count by a subset recurrence for the best change at each cardinality. Verify that permitting no swaps reproduces the previous comparison. Require absolute agreement within 1e−10 and stop interpretation on any failure.

If every fixed range keeps the original strict sign, report this even when the relaxed range allows reversal. If only some signs survive, distinguish material ranking from forecast gain. A reversal in a bound demonstrates a possible consequence of the declared identification error. No probability, physical registration tolerance or claim about new storms follows.
