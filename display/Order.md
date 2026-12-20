# The frost reading helped under every allowed blend. The material ranking could flip.

We asked whether earlier illumination changed which prediction was closer to the reference. The **four-bit arrival reading** reduced error under every allowed light assignment and blend weight in all 12 forecast comparisons. The preference between the table and neural materials was much less stable when they received predicted frost.

All scores measure the same interaction. How much does reversing the weather change the effect of 180 seconds of idling with defrost compared with parking? We compute the signed difference of these two action effects in linear intensity and score its absolute error. A lower error is better.

[Fixed design](Balanced.md) · [Exact report](balanced.txt) · [Calculation](balanced.py) · [Independent check](audit_balanced.py)

## Results

| Comparison | Cases | Stable throughout | Reversal observed | Unresolved |
|---|---:|---:|---:|---:|
| Arrival reading vs weather and order alone | 12 | 12 | 0 | 0 |
| Table vs neural with replay states | 4 | 4 | 0 | 0 |
| Table vs neural with forecast states | 8 | 0 | 6 | 2 |

The first row crosses two replay step sizes, two light groups and three materials. The second holds the state at its replay value. The third uses each of the two forecasts. These comparisons share the same 512 training nights and 64 probes per night.

In every forecast comparison the upper bound on the error gap (with reading minus without) was below −0.026. With replay states the table always had the smaller error. Neither result establishes that one method looks better to a viewer.

### Which material rankings changed?

The entries below give the earliest sampled previous-frame weight at which some assignment reversed the instantaneous ranking. They are examples of reversibility, not estimates of the smallest possible weights.

| Forecast state | Lights | Instantaneous winner at both steps | 2 s | 10 s |
|---|---|---|---:|---:|
| Weather and order | In plane | Table | 2/64 | 2/64 |
| With arrival reading | In plane | Table | 2/64 | 3/64 |
| Weather and order | Outside plane | Neural | Unresolved | Unresolved |
| With arrival reading | Outside plane | Neural | 2/64 | 1/64 |

For example, under the four outside lights with the arrival reading and 10 s replay, the table's error exceeded the network's by 0.00000226 at zero weight. With previous lights (1, 3, 0, 2) for current lights (0, 1, 2, 3) and weight 1/64, the table's error was smaller by 0.00000161. These gaps are tiny. The two unresolved cases favored the network at every sampled weight, but the continuous bounds crossed zero. We cannot claim either stability or reversal there.

## What was varied

Every current light and every preceding light appears once in an assignment. A light cannot precede itself. There are 14,833 assignments among the eight in-plane lights and nine among the four others. Each uses one shared assignment and weight across all sites, branches, nights and renderers. We blend the prediction and reference identically. Opposite signed errors can cancel before computing absolute error.

The [report](balanced.txt) gives the instantaneous gap, sampled extrema, conservative continuous bounds and the first reversing assignment when found. The sign is first minus second in the comparison table. Divide k by 64 for the weight. The sampled range ends at 1/2 because swapping the roles of the lights and inverting the assignment covers the other half.

## Verification and scope

Run `python -B display/test_balanced.py`, `python -B display/balanced.py` and `python -B display/audit_balanced.py` from the repository root. The calculation reproduced all 36 earlier instantaneous interaction errors, verified blending before forming the signed contrast and checked every listed reversal directly. The audit reuses the same forecasts and materials. It computes illumination using half angles, blends residuals directly and obtains assignment extrema by subset recursion. It also verifies the continuous bounds using separate optimizations for the two endpoint choices and the two curvature allowances.

The bound permits numerical uncertainty and concerns the declared linear model only. The instantaneous comparisons were already known. No additional night, engine capture, camera motion, adaptive rejection, or perception test enters this analysis.
