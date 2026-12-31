# What saturation changes about a stored forecast

For a warm catchment, a forecast that predicts the final soil water exactly may still predict the wrong amount of runoff. This example uses the [reduced hourly equations](Plan.md). It excludes pond feedback, changing area and evaporation. The initial soil water is above the start of recharge. We express all stocks and fluxes as water depth in mm over one fixed land area.

## Two storms, one ending soil state

Let C = 59.4 be the excess capacity above the recharge threshold, r = exp(−1/48) the soil retention factor, and s = exp(−1/840) the groundwater retention factor. Start with excess C−8. Compare 10 mm then 5 mm with 5 mm then 10 mm. Both deliver 15 mm. The first storm fills the soil in hour one and sheds 2 mm. The second ends its first hour 3 mm below the cap before recharge.

In hour two both reach capacity because C(1−r) is less than 5 and C(1−r)+3r is less than 10. They finish with the same soil excess rC. Yet the first storm supplied an extra d = 3(1−r) mm of recharge in hour one, about 0.06185 mm. Subtracting the second history from the first gives

| Two-hour outcome | Difference in mm |
|---|---:|
| Soil | 0 |
| Groundwater | s²d |
| Cumulative release | (1−s²)d |
| Cumulative runoff | −d |

The four differences sum to zero. Recharge transfers water internally. Counting it again as loss would break the balance. These are identities for the stipulated update, not measurements of a pond or river.

## A short formula for endpoint soil

For hour i, write pᵢ = min(Pᵢ,10) for rate-limited input and x for starting soil excess. Its terminal soil map is

    fᵢ(x) = min(rx + rpᵢ, rC).

A sequence can be stored as (a,b,c) representing min(ax+b,c). If the next sequence is (d,e,f), the combined triple is

    (da, db+e, min(dc+e,f)).

This follows by substitution since d is positive. The operation is associative with identity (1,0,+∞). The first entry is fixed by the block length. Thus two forcing-dependent numbers suffice for this soil endpoint at any starting excess. The formula includes a nonlinear cap operation.

For a storm of n known hours, writing a = rⁿ leaves b as a discounted sum of the rate-limited inputs. The cap term c is a minimum over possible last saturation times. Dropping it would permit terminal states above the one-hour cap. The triple does not itself compute the amount shed at each earlier capacity crossing.

## Runoff as a function of the initial soil

Now ask for cumulative runoff for any x in [0,C] supplied **after** the forecast is encoded. Restrict the inputs to (0,10) so the rate limit never binds. Before the first saturation, the uncapped water just before recharge in hour i equals

    r^(i−1) x + Σ_{j=1}^i r^(i−j) pⱼ.

Define Tᵢ as the x at which this expression reaches C. Equivalently,

    p₁ = C−T₁
    pᵢ = C(1−r) + r^(i−1)(Tᵢ₋₁−Tᵢ)  for i ≥ 2.

Suppose C > T₁ > ⋯ > Tₙ > 0. Then for Tᵢ < x < Tᵢ₋₁ with T₀ = C, the first overflow is in hour i. The runoff in that hour has slope r^(i−1) with respect to x. Subsequent soil states no longer depend on x because the cap has reset the soil. Below Tₙ runoff is zero. Continuity at each threshold therefore gives the exact total

    R(x) = Σᵢ λᵢ max(0,x−Tᵢ)
    λᵢ = (1−r) r^(i−1) for i < n,    λₙ = r^(n−1).

All corners have positive slope changes. This is also an exact one-hidden-layer rectified-linear representation with thresholds set by the input, without fitting. It applies to the stated ordering of thresholds. It does not assert that every forecast has n distinct corners.

In this class the entire runoff function determines every Tᵢ, hence every pᵢ. For n = 24, choosing Tᵢ = C−i/4 gives strictly interior thresholds and admissible rates. Small perturbations preserve those properties. Any fewer than 24 linear measurements of the 24 rates have a nonzero null direction. Two sufficiently close rate vectors along that direction have the same measurements and different runoff functions. Exact recovery for every starting state is therefore impossible from that many linear measurements. Keeping all 24 rates suffices.

The [continuous encoder calculation](Width.md) strengthens this argument on a separate family. Both statements concern a stored forecast queried at different initial states. A solver that already knows the initial state can instead update the stocks and cumulative transfers directly. Its storage need not grow with the number of elapsed hours.
