# Checking runoff by accumulating overflow

The [first-saturation argument](Runoff.md) assumes decreasing thresholds. We checked that result using a different derivation that also works when thresholds arrive out of order. The reduction still assumes fixed land area, hourly steps, nonnegative initial soil excess, and no evaporative loss or other exchange.

For nonnegative input Pᵢ in mm let pᵢ = min(Pᵢ,10) and define

    Bᵢ = sum of pⱼ/r^(j−1) for j from 1 through i
    Tᵢ = C/r^(i−1) − Bᵢ
    Mᵢ = min(T₁,…,Tᵢ)
    Hᵢ(x) = max(0,x−Mᵢ),    H₀(x) = 0.

Here r is the one-hour soil retention factor and x is the initial excess. A decrease of Mᵢ records a newly restrictive capacity condition. It need not occur at every hour.

## Two sources of runoff

The rate limit immediately sheds Pᵢ−pᵢ. Write Oᵢ for additional overflow at the storage cap. Let Lᵢ be the sum of Oⱼ/r^(j−1) through hour i. Before imposing the cap at hour i, the entering water plus accepted input is

    r^(i−1) [x + Bᵢ − Lᵢ₋₁].

Subtracting C and taking the positive part gives Oᵢ/r^(i−1) = max(0,x−Tᵢ−Lᵢ₋₁). Therefore Lᵢ is the maximum of Lᵢ₋₁ and x−Tᵢ. Starting at zero gives Lᵢ = Hᵢ(x) even at a tie. This also gives the soil endpoint Xᵢ = rⁱ[x+Bᵢ−Hᵢ(x)].

The total runoff through hour n follows by summing the successive increments with their original weights.

    Rₙ(x) = Σᵢ(Pᵢ−pᵢ) + Σᵢ₌₁ⁿ r^(i−1) [Hᵢ(x)−Hᵢ₋₁(x)]
           = Σᵢ(Pᵢ−pᵢ) + Σᵢ₌₁ⁿ λᵢ Hᵢ(x),

where λᵢ = (1−r)r^(i−1) for i < n and λₙ = r^(n−1). In the ordered, rate-unlimited family, Mᵢ = Tᵢ and the first term vanishes. This recovers the original formula. Outside that family, inserting the raw thresholds instead of their running minima can decrease cumulative discounted overflow, as if the soil had recovered earlier runoff.

## Other stores and the cost of representation

The groundwater retention factor is s. Recharge in hour i is (1−r)r^(i−1)[x+Bᵢ−Hᵢ(x)]. Thus

    Gₙ(x) = sⁿ G₀ + (1−r) Σᵢ₌₁ⁿ s^(n+1−i) r^(i−1) [x+Bᵢ−Hᵢ(x)].

Cumulative release is x + G₀ + Σᵢ Pᵢ − Xₙ(x) − Gₙ(x) − Rₙ(x). This identity is for groundwater release before routing. A receiving pond is outside this calculation.

For either runoff or groundwater, coincident minima share a single rectified linear function. On a bounded interval [l,h], a minimum at or above h contributes zero. One at or below l contributes an affine term. The remaining distinct minima are the only interior slope changes. This gives an exact shared set of functions for several outputs in the restricted regime. Coefficients depend on the forecast and the fixed physics. No training is involved. Computing the minima still requires reading the forcing, and negative powers of r can cause numerical issues for long horizons. There is no measured speed advantage.

For runoff alone the slope is between zero and one since all λᵢ are positive and sum to one. Moving every minimum by at most ε while keeping the bypass term fixed changes runoff by at most ε at every query. The corresponding bound for groundwater is ε times the sum of the nonnegative coefficients on Hᵢ in its expression above, which is at most (1−rⁿ)ε. These are error bounds for a particular representation. They do not guarantee that independently rounded outputs conserve mass.
