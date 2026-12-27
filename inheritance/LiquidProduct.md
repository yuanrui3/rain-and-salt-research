# A liquid shortcut saved another 1,457 active updates

Extending the [frozen interval calculation](FrozenProduct.md) to liquid intervals reduced active updates from 5,722 to 4,265 on the same synthetic histories. The uniform half-hour replay used 7,712. Coverage and frost codes matched at every boundary. No final material differed above tolerance. The widest batches still required 11,808 padded updates under every policy.

## Why the sign test changes in liquid water

Let h be signed heat, a the constant forcing, b positive damping and d elapsed hours. A positive step ends at (h + ad)/(1 + bd). Starting above zero, compute a candidate endpoint as if every step used this formula. With n full half-hours, factor q = (1 + b/2)⁻¹ and remaining duration u in hours, this gives

    full = qⁿ h + (a/b)(1 − qⁿ)
    end  = (full + au)/(1 + bu).

If a is nonnegative every step stays positive. If a is negative, once the candidate becomes nonpositive it stays nonpositive. A strictly positive candidate endpoint therefore certifies a fully liquid interval in exact arithmetic. The final rime is zero. We collapse only intervals longer than half an hour. Other cases use the earlier strict frozen product or the original half-hour steps.

Ignoring damping in the test fails. Start at 1.25 with a = −1 and b = 2 for an hour. The linear endpoint is 0.25. The first half hour actually leaves 0.375 and the second ends at −0.125, when rime can accumulate. Across the replay a positive linear endpoint would have admitted 31 invalid liquid shortcuts.

## Reproduction and scope

The first row counts frozen and liquid collapses, linear admissions and invalid linear admissions. Work columns count active updates, padded updates with 164 lanes, then 32-slot padded updates in input order and sorted by step count. Byte counts give coverage and frost discrepancies at intermediate and final boundaries.

```
collapsed 958 717 748 31
uniform 7712 11808 13824 9216
frozen 5722 11808 13824 7104
both 4265 11808 11904 5888
bytes 0 0 0 0 material 0
```

Across 3,280 interval visits the maximum absolute differences were about 1.78 × 10⁻¹⁵ for heat and 2.22 × 10⁻¹⁶ for rime, below 10⁻¹⁰. The independent traversal agreed on every phase decision. All 656 final history and schedule combinations matched to 10⁻¹² in roughness and normal components with the original reference gates.

The [design](LiquidProductPlan.md) charges one update per collapse. The [calculation](liquid_product.py) uses logarithms and exponentials. The [work counts](LaneWork.md) omit those costs and any scheduling overhead. They cannot establish a speedup. This matches a discrete synthetic reference on 164 reused pairs. [Constructed near-zero inputs](LiquidZero.md) expose a failure outside that replay.

Run `python -B inheritance/test_liquid_product.py` for the [scalar controls](test_liquid_product.py).
