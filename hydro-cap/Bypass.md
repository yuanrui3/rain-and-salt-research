# A reported rain total can include water that never enters the soil

The [earlier timing proof](Timing.md) limited hourly input to the infiltration rate. When rain can exceed that rate, moving rain later can **reduce** terminal moisture. The favorable soil and runoff extrema still have a common witness. To construct it, move the water that can reach the soil, then restore any required bypass.

This [extension](BypassPlan.md) keeps n equal steps with fixed retention 0 < r < 1 and fixed excess capacity C > 0. Allow any starting excess x in [0,C]. Raw hourly inputs pᵢ are in [0,U] with total A. The intake limit K is positive. For each hour define

    vᵢ = min(pᵢ,K),     V = min(U,K)
    yᵢ = min(C,xᵢ₋₁ + vᵢ),    xᵢ = r yᵢ
    aᵢ = yᵢ − xᵢ₋₁,     R = A − Σaᵢ.

The admitted amount aᵢ excludes both rate bypass and rejection at capacity. R includes both. If U or A is zero there is only the dry schedule. Otherwise write k = floor(A/U) and b = A−kU.

## Two different totals matter

The least possible sum of the vᵢ is L = kV + min(b,K). The greatest is H = min(A,nV). The lower bound follows from concavity of min(p,K) on the raw input box intersected with the total constraint. A minimum occurs at a vertex, where at most one entry is strictly between zero and U. The upper bound follows from each vᵢ ≤ pᵢ and vᵢ ≤ V. Spreading A equally attains it.

* **Smallest terminal soil.** Pack the raw amount A into the earliest hours at rate U. This packs the effective amount L into the earliest hours at rate V.
* **Largest terminal soil.** Pack H into the latest hours at rate V. If A exceeds H, every effective slot is full. Distribute the remaining A−H over their spare raw capacity U−V.

For a fixed effective total the adjacent transfer argument applies directly to v. The earliest and latest such vectors are each componentwise nondecreasing in that total. This proves both extrema. The argument does not require a lower bound on V or the committed-state restriction x ≤ rC.

For example, take two hours, C = 10, x = 0, r = 9/10, U = 6, K = 4 and A = 6. The latest raw input (0,6) leaves 3.6 mm and sheds 2 mm. The latest effective schedule (2,4) leaves 5.22 mm and sheds nothing. The earliest raw schedule (6,0) leaves 3.24 mm. This is an arithmetic counterexample to using the latest raw schedule for the upper bound.

## One history attains both favorable extrema

Let B be the sum admitted by the all-U schedule. It maximizes every pre-recharge stock. Since total admission is yₙ + (1−r) Σᵢ₌₁ⁿ⁻¹ yᵢ − x, no other schedule admits more. This gives R ≥ max(0,A−B).

For **any** schedule, replay just the amounts admitted at each hour as the new raw inputs. Each aᵢ is nonnegative, at most V and no greater than the spare capacity at that step. Induction gives the original stocks, now with zero rejection. Apply this observation as follows.

1. If A ≥ B, interpolate between the all-U schedule's admitted vector and the all-U raw vector until their sum is A. Both inputs give identical stocks and are componentwise ordered, so all intermediate schedules give those same stocks. The terminal amount is the largest possible. Runoff is A−B.
2. If A < B, then H = A. Start with the latest effective schedule. If nothing is rejected, it already attains both goals.
3. If that schedule rejects water, its first rejection fills the soil. The all-U schedule also fills it at that hour by monotonicity. All later effective inputs on both schedules equal V, so the final stocks agree even if the soil later drops below saturation. Replace both schedules by their admitted vectors. Their sums bracket A. Interpolate between those vectors to restore A. Both endpoints obey the linear update without rejection and its linear capacity inequalities. Their interpolation does too. It retains the common terminal stock and sheds nothing.

When two bracketing sums coincide either endpoint suffices. Equality at the storage cap is permitted. This proof covers a single hour and exact multiples of U without adding a spurious partial hour.

## Maximum runoff still uses the raw input

Each pre-recharge stock is concave in the input vector because the rate and capacity caps preserve concavity here. Thus R is convex on the fixed-total set. It attains a maximum at a raw vertex. Moving each dry hour to the end can only increase subsequent wet-hour entering stocks and rejection. As in the earlier proof, it suffices to check the possible positions of the one partial amount among k full hours followed by dry hours. If b = 0, test only the full hours followed by zeros. These are raw amounts, with bypass retained in the accounting.

The [verification protocol](BypassCheckPlan.md) distinguishes integer schedules from the continuous feasible set. The result assumes the block total is the only timing constraint. It does not cover replacing the unknown input by a mean rate when hourly limits, evaporation or water area depend on the state.
