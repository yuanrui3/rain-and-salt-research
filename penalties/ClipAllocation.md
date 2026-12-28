# The same pooled timing table can favor either penalty

In linear light, two evaluations with the same overall frequencies of early and late updates could give **opposite rankings**. Both used the original 164 synthetic storms, the same 15° light ring and exactly the same predictions. The difference was which storms had a slightly higher probability of receiving mismatched updates.

At gain 64 the lower penalty won under every allocation we allowed. The coarse solver beat both fitted methods throughout in both readouts.

## What stayed fixed

Let qᵢ be the probability that the wet-first and dry-first histories of storm i update at different times. Each history still uses each time half the time. The two matched cells each have probability (1 − qᵢ)/2 and the two opposite cells each have probability qᵢ/2. Keeping the average qᵢ at 1/2 gives each of the four cells a pooled frequency of one quarter.

We allowed qᵢ to vary from 1/2 − ε to 1/2 + ε. All methods and all sites within a storm used the same allocation. At ε = 0 this recovers the [independent timing comparison](ClipPair.md). At ε = 1/2 any conditional mismatch probability is allowed, subject to that pooled constraint.

| Readout | Independent | Smallest allowed difference | Largest allowed difference |
|---|---:|---:|---:|
| Linear | −0.003372 | −7.473385 | 7.466640 |
| Gain 64 | 4.412884 | 3.753916 | 5.071852 |

The entries are higher minus lower **mean squared** contrast error multiplied by 10⁹. The extrema use ε = 1/2. A negative difference favors the higher penalty. These are mathematical signs of small differences on known synthetic inputs.

In linear light equality first became possible at ε ≈ 0.000225721. The corresponding mismatch probabilities are about 49.97743% and 50.02257%. Any larger allowance permits a strict reversal. This sensitivity arises because the two scores were already close under independence.

## Why sorting suffices

Each storm contributes a matched difference plus qᵢ times the change from matched to opposite timing. Moving probability from a smaller change to a larger one cannot decrease the total. To maximize, give the largest 82 changes the upper probability and the rest the lower probability. Reverse the assignment to minimize. The two limits therefore move linearly and symmetrically away from the independent score. Divide its absolute value by the full width at ε = 1/2 to obtain the first tie when attainable.

Using increasing storm ID to resolve equal changes in the ascending sort produced the same selected 82 storms in both readouts. Transferring either assignment therefore gave exactly the other readout’s corresponding extreme. This statement concerns that particular tie rule.

[Plan](ClipAllocationPlan.md) · [Code](clip_allocation.py) · [Output](clip-allocation-checked.txt) · [Independent checks](test_clip_allocation.py). Run `python -B penalties/clip_allocation.py` and `python -B penalties/test_clip_allocation.py`. Output lists the independent, minimum and maximum unscaled differences, first tie allowance and strict reversal flag. Transfer rows apply the first readout’s minimizing and maximizing assignments to the second. The 0 label denotes linear light.

We selected allocations using known scores to find the range allowed by a pooled table. We have no evidence that any actual scheduler follows these allocations.

[Resolving the ties differently](ClipOverlap.md) shows how much storm membership can change at the same optimum.
