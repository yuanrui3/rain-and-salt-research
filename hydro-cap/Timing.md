# A rain total can settle some outing decisions without a timing forecast

Suppose an hourly forecast gives only the total input over a block. Which endings are still possible? In the [warm reduction](Plan.md) there is a sharp answer for a route requiring at least a given terminal soil stock and at most a given amount of runoff. **One admissible history simultaneously maximizes terminal soil and minimizes runoff.** Checking just the earliest and latest rain can nevertheless miss the worst runoff.

The [scope](TimingPlan.md) is a committed starting soil excess x in [0,rC], retention r between zero and one, pre-recharge excess capacity C and n whole hours. Write h = (1−r)C. Each hourly input pᵢ lies in [0,U], with h ≤ U and U at most the modeled intake limit. The only information about the timing is the total A = Σpᵢ. Every split satisfying these constraints is allowed. Let yᵢ be the held excess just before recharge. In mm,

    x₀ = x
    yᵢ = min(C,xᵢ₋₁ + pᵢ)
    xᵢ = r yᵢ
    R = A + x − yₙ − (1−r) Σᵢ₌₁ⁿ⁻¹ yᵢ.

Here R is cumulative overflow on land. The identity follows by summing the rejected input each hour. Admitted water includes water that later leaves the soil as recharge.

## End soil and minimum overflow

The earliest schedule fills hours from the beginning up to U, with one partial hour as needed. The latest fills from the end. The former minimizes terminal soil and the latter maximizes it. To see this, move an amount b from an hour to its immediate successor while respecting both input limits. The first ending stock falls by at most rb. The next hour's pre-cap sum therefore rises by at least (1−r)b. All later updates are monotone in entering stock. Repeated adjacent moves reach the latest schedule from any other. Moving in reverse gives the earliest.

Let B be the total admitted when every hour receives U. This full schedule maximizes every yᵢ by monotonicity. Since all coefficients on yᵢ in the expression for A−R are nonnegative, B is an upper bound on admission for any schedule. Consequently R ≥ max(0,A−B).

The following constructions attain this minimum and the largest possible final stock together.

1. If the latest schedule sheds nothing, use it.
2. Otherwise its last pre-recharge stock is C. Indeed, the latest inputs are nondecreasing. At any first saturation the newly supplied amount must be at least h because the entering state is at most rC. Every subsequent input therefore maintains saturation. The all-U schedule also ends full before recharge.
3. Replace the all-U schedule by its accepted amounts at each step. This vector has sum B, reproduces every stock and sheds nothing. For A ≥ B, interpolate the inputs from this vector toward the all-U vector until their sum is A. The stocks are trapped between identical lower and upper trajectories. Thus final soil is rC and runoff is A−B. If B = nU there is no need to interpolate.
4. For A < B, first scale the entire latest schedule down by a common factor until the **uncapped** final pre-recharge amount is exactly C. This is possible because that amount is affine in the factor, below C at zero and at least C at one. No earlier uncapped amount can exceed C. A first strict excess would require an input above h, and the nondecreasing remaining inputs would keep the uncapped amount strictly above C through the end. The scaled schedule therefore sheds nothing and ends full. Its sum is at most A. Interpolate it with the accepted vector of sum B to give total A. Both endpoints obey the linear uncapped equations and the capacity inequalities. Their interpolation does too, keeps the final pre-recharge stock C and sheds nothing.

No uniqueness is required. A zero input block and an exact saturation tie with no rejection are covered by the first case.

## Maximum overflow

Each yᵢ is concave in the full input vector, by induction using the minimum of a concave function and a constant. Hence R is convex. On the bounded set of input schedules with fixed sum, a maximum is attained at a vertex. A vector with two interior entries is not a vertex since one can transfer a small amount in either direction between them. Thus some maximizing schedule has k = floor(A/U) full hours, one partial hour of amount A−kU if positive and zeros elsewhere.

There is no need to enumerate the positions of the zeros. Removing a dry hour before a positive input leaves all subsequent inputs in order with a weakly higher entering stock. Both the new stock and the rejection at each later wet hour are nondecreasing in the entering stock. Appending the removed dry hour at the end adds no runoff. So test only the k+1 possible positions of the partial amount among the full hours, followed by zeros. With no remainder just test the full hours first. This requires at most n schedules of n steps including the empty case, with no timing grid or neural fit.

In the [two-hour case](Runoff.md) with x = C−8, U = 10 and A = 15 mm, putting 5 before 10 sheds 3(1−r) mm more than the earliest schedule. A second example with C = 10, r = 9/10, x = 8, U = 4 and A = 5 over three hours illustrates why checking two endpoint schedules is insufficient. The earliest (4,1,0) sheds 2. The latest (0,1,4) sheds 1.38. The interior placement (1,4,0) sheds 2.1. These values follow from direct substitution. They are manufactured arithmetic examples, with no measured catchment.

## What a planner can conclude

For a minimum final soil m and maximum runoff b, **every** schedule qualifies precisely when the earliest final stock reaches m and the maximum runoff stays at or below b. These worst cases can come from different schedules. **Some** schedule qualifies precisely when the latest final stock reaches m and max(0,A−B) ≤ b. Here the common favorable witness is essential. Independent extrema alone would not justify that implication.

All four extrema are continuous and nondecreasing in starting excess because each fixed schedule has these properties, with a common Lipschitz bound from the update. Thus the sets of x passing the universal and existential tests are each closed intervals, possibly empty. When several totals share an uncertain initial x, the [common-state sweep](Shared.md) can use these two interval families separately. It gives sharp lower and upper probabilities over the allowed timing choices if all combinations of member timings are permitted and the member weights are fixed. A shared storm profile or another dependence may make those bounds unattainable.

These tests can identify packets on which better timing predictions could change the recommendation. They cannot assign probabilities inside an unspecified timing range. They also cannot infer mushroom availability from soil alone. Charging the work of bounding schedules matters in any comparison with a learned predictor.
