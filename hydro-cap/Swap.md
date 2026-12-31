# A wrong storm and a wrong response can pass the same checks

In a constructed example the forecast supplies the wrong distribution of rain trajectories. The response model also makes an error. Together they reproduce the entire correct distribution of predicted outcomes, including the trip decision. Even the final water balance is correct separately for each supplied storm. **Checking the balance partway through the storm exposes the error.**

This [negative control](SwapPlan.md) uses the [seven-hour pulse example](Continuous.md) and a deliberate permutation. It is not a claim about any fitted network. Its purpose is to distinguish a check on the distribution of outputs from a check of the physical response to the same input.

## Two cancellations

Let T swap the second and third bits in each word. It is its own inverse. It maps the four distinct unit-weight words of A to those of B, and leaves the common word 0001 unchanged. Thus applying T to an A sample gives a B sample, and conversely. The two laws give identical distributions of rainfall depth for every interval considered individually.

Suppose A is the actual conditional weather law and a system supplies B. Let F map a trajectory to the complete history of output states and transfers in the [warm cell](Plan.md). The faulty model reports F(Tx) on input x. For x drawn from B, the result has exactly the distribution of F on A. This holds jointly over all outputs and times, even for a deterministic function of that history such as the fixed photo event. The same statement holds in reverse. It need not hold for the joint distribution of **input and response together**.

| Forecast | Response | Predicted success when A is true | Predicted success when B is true |
|---|---|---:|---:|
| Correct | F | 3/7 | 4/7 |
| Opposite | F | 4/7 | 3/7 |
| Correct | F after T | 4/7 | 3/7 |
| Opposite | F after T | 3/7 | 4/7 |

With a successful outing worth +1, failure −1 and home zero, either fault alone costs 1/7 in conditional expected utility. Together they cost zero. The conditional expected excess Brier score for the outing is 1/49 with either fault alone and zero with both. These are expected values under the specified probabilities, not estimates from one outcome.

## Test against the original forcing

Write Bₜ for the sum of soil excess and groundwater at hour t plus all surface runoff and groundwater release since the start. Write Pₜ(x) for cumulative input under x. By conservation, the reported Bₜ from the faulty response minus the true initial total minus Pₜ(x) is exactly

    Pₜ(Tx) − Pₜ(x).

For x = (a,b,c,d), the seven integrated depths are 4.5 times (a,a,b,b+c,c,d,d) mm. Their cumulative discrepancy is zero at hours 0, 1 and 2, equals 4.5(c−b) mm at hours 3 and 4 and returns to zero at hours 5, 6 and 7. At either informative checkpoint, the signed mean vanishes because both orientations have equal weight. The mean absolute discrepancy is **18/7 mm** under either law. A check using the reordered forcing for both sides would always report zero. Keep the original supplied trajectory outside the model when computing this diagnostic.

The wrong response also has a physical error at the terminal time. For the single middle pulse, the difference in final soil magnitude is 4.5 r³(1−r²), approximately 0.17252 mm, with r = exp(−1/48). This case alone contributes more than 0.0246 mm to the mean absolute terminal soil error under either supplied law. It has mass 1/7. There is no assumption about cancellation on other members.

## Could this particular response use only the prefix?

Consider A and compare 0011 with 0001. Both provide a dry history through hour three. Other physical inputs and starting stocks are fixed. Under T, one has accumulated 4.5 mm by then and the other zero. The soil predictions at that hour differ by 4.5 r mm, since neither case saturates. Any deterministic response to the same physical prefix must miss at least one of these *faulty target values* by at least 2.25 r mm. Their masses are 1/7 and 3/7, so their contribution to the mean absolute discrepancy from those targets is at least 4.5 r/7 mm.

This last bound diagnoses an impossible prefix representation of the deliberate error. It is not an error floor for predicting the correct water evolution. It excludes identifying metadata, scenario weights and any future inputs from the response function. An issued forecast can already contain those later values when the action is chosen. The distinction is whether a predictor of the physical state at an earlier time can use them.

[Exact checks](check_swap.py) use the weighted words, cumulative forcing differences and scalar bounds, without running a learned system. All thresholds and input constructions remain synthetic.
