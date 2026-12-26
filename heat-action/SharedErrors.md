# What repeated material inputs reveal about the action error

The [two opposite rankings](ActionBounds.md) allow four distinct inputs to a decoder. A repeated input can remove some of that freedom. The position of the repetition matters.

Consider a fixed site. Write the four signed errors in order as a and b for parked and idling under rain first, followed by c and d under cold first. We can use scalar roughness errors or vector differences of unit normals. Suppose we know which endpoints must have identical errors. A sufficient reason is that **both** the prediction and reference use deterministic lookups and receive identical inputs at those endpoints. An equal frost byte alone does not establish this if a model receives other features.

For example, if a = b, the first response error vanishes. The second response then accounts for the whole interaction and the mean squared response error is exactly half the interaction loss. In contrast, a = c means both parked errors agree. That equality generally leaves a range of possible response losses.

## All fifteen equality patterns

E is the mean of the four squared error lengths, I is ‖(b−a)−(d−c)‖² and A is the mean of ‖b−a‖² and ‖d−c‖². A repeated digit forces equality. Distinct digits allow, but do not require, different errors. For example 0102 means a = c. The table assumes E and I are nonnegative. Its ranges are exact for unconstrained errors. They are also sharp for sufficiently small errors when the reference and prediction lookups are free to vary as described below.

| Input pattern | Largest feasible I | Minimum A | Maximum A |
| --- | --- | --- | --- |
| 0000, 0011 | 0 | 0 | 0 |
| 0101 | 0 | 0 | 4E |
| 0110 | 16E | I/4 | I/4 |
| 0001, 0010, 0100, 0111 | 16E/3 | I/2 | I/2 |
| 0012, 0122 | 8E | I/2 | I/2 |
| 0102, 0121 | 8E | I/4 | 4E − I/4 |
| 0112, 0120 | 16E | I/4 | 2E + I/8 |
| 0123 | 16E | I/4 | 4E |

As a concrete comparison set E = 0.01 and I = 0.04. With three input identities the response error can be exactly 0.02 (0012), anywhere from 0.01 to 0.03 (0102), or anywhere from 0.01 to 0.025 (0112). Retaining the number of identities would miss these distinctions.

![The three possible single equalities yield different ranges for response loss at the same endpoint and interaction losses.](shared_errors.svg)

The [figure](shared_figure.py) divides both losses by E. Gray shows the full range without an equality. The green line or triangle shows the range left by each example. The orange slice uses I = 4E.

## Why the bounds are sharp

Decompose the four errors into common level m, history h, action s and interaction q.

    a = m + h − s − q
    b = m + h + s + q
    c = m − h − s + q
    d = m − h + s − q

The four columns are orthogonal with squared length four. Consequently

    E = ‖m‖² + ‖h‖² + ‖s‖² + ‖q‖²
    I = 16‖q‖²
    A = 4(‖s‖² + ‖q‖²).

Each equality identifies two components up to sign. For example a = c forces h = q, so E must cover two copies of I/16 before allocating any energy to s. This gives A ≤ 4E − I/4. If instead b = c, then h = −s and the cost of s doubles, giving A ≤ 2E + I/8.

The [calculation](shared_errors.py) links equal components with signed edges. In a connected component every member is a signed copy of one vector. A contradictory cycle forces that vector to zero. Allocate the total E among the remaining independent components, including m. Each unit allocated to a component contributes a fixed pair of amounts to I and A. For E positive the possible (I/E, A/E) values fill the convex hull of those pairs. At fixed I/E the ends of the vertical section lie on edges or vertices. Mixing the underlying **energies** achieves all intermediate A. When E is zero all errors vanish.

A scalar amplitude per component suffices. For E ≤ 1/4 each resulting endpoint error e has |e| ≤ 1 because e² ≤ 4E. For roughness use prediction (1+e)/2 and target (1−e)/2. For normals assign the pair (±e/2, 0, √(1−e²/4)), with the plus sign for the prediction. The vector difference is (e,0,0). Both constructions respect every required equality. These are possible lookups, without a claim about a fixed trained model or a fixed reference material.

The [checks](test_shared_errors.py) enumerate the equality patterns, reconstruct the scores directly from scalar and normal lookups, and verify feasible and infeasible sections. The bounds also apply to averages within a common pattern because the inequalities are linear. Do not apply one row to averages across different patterns. Sharing inputs between different observations can further restrict which extremes are simultaneously attainable. No replay outcomes enter these calculations.

For labels shared across observations, the [pooled criterion](PooledIdentification.md) tests whether the two aggregate scores suffice for every lookup.
