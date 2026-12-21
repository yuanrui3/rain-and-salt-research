# Perfect updates on sampled durations can miss the sign of an order effect

Suppose we knew the exact update for every starting state under either of two weather conditions, for every positive multiple of eight minutes. Suppose each update also came from a smooth autonomous scalar flow, with bounded positive speed and exact agreement under subdivision. **Even this would not determine which weather order leaves a larger reading after two minutes of each condition.**

This is an example of [system aliasing](https://arxiv.org/abs/1605.06973). [Zeng and colleagues](https://arxiv.org/abs/2204.14021) study sampling criteria for nonlinear dynamics. We give an elementary example tailored to the sign of a switched response. It requires no oscillation of the observed state, missing state variable, numerical error or learned model.

## Two compatible dynamics

Measure time in units of eight minutes, the duration step in the [synthetic generator](../transition/rollout.py). Let x be a dimensionless cumulative reading, initially zero. Call the conditions wet and dry simply to label the two updates. For σ equal to +1 or −1, define

    hσ(u) = u + (σ/8) sin(2πu)
    Wσ(t,x) = hσ(hσ⁻¹(x) + t)
    D(t,x) = x + 2t.

Since 1 − π/4 ≤ hσ′ ≤ 1 + π/4, hσ is strictly increasing, onto and smoothly invertible. The wet speed is hσ′(hσ⁻¹(x)), a positive function of the current state only. Dry speed is always larger. Both flows preserve the order of starting states. Each is the identity at time zero and composes exactly under any subdivision of one unchanged forcing. A preview committed at an arbitrary intermediate time cannot change the endpoint under that forcing.

For any integer n, hσ(u+n) = hσ(u)+n. Thus Wσ(n,x) = x+n for every x and both signs. The dry update is shared. All compositions with grid-aligned event lengths agree, even if we observe the entire state at each boundary and can choose the next forcing adaptively. This includes the generator's 184-minute washout duration. The construction does not claim to match the generator's physical update.

## One change of forcing

Use t = 1/4 for each event. Since hσ fixes both 0 and 1/2, the two endpoints are exact.

| Dynamics | Wet then dry | Dry then wet | Wet first minus dry first |
|---|---:|---:|---:|
| σ = +1 | 7/8 | 5/8 | +1/4 |
| σ = −1 | 5/8 | 7/8 | −1/4 |

Even the unordered pair of final readings agrees. A threshold at 3/4 gives opposite answers about which order crossed it. Any predictor using only the grid observations has worst-case absolute error at least 1/4 on the signed contrast, since the two possible contrasts are 1/2 apart. Reporting zero attains the bound for this pair. Following both histories with the same dry interval adds the same amount to every cell and leaves the contrast unchanged.

The eight-minute unit is arbitrary. For any fixed finer time grid the construction can use that grid as its unit, moving the disputed event lengths with it. This does not say that sampling more finely fails for a fixed pair of flows.

## What would distinguish them?

A single wet reading from zero at two minutes would give 3/8 or 1/8. At the exact time, symmetric error strictly below 1/8 keeps these intervals disjoint. Equality permits a shared observation at 1/4. With nonnegative observation times, timing error at most d in normalized units and reading error at most b, a sufficient condition is

    b + (1 + π/4)d < 1/8.

For example, with b = 1/16 and timing accurate to 15 seconds, d = 1/32. Since 1 + π/4 < 2 the strict inequality holds. This distinguishes these two candidates only. Neither a single probe nor this example identifies arbitrary dynamics.

An additional structural restriction can also help. If the wet scalar velocity were monotone in x on the entire real line, the observed unit-time translation would force it to be constant. Differentiate W(1,W(t,x)) = W(t,W(1,x)) at t = 0. Because W(1,x) = x+1, this gives v(x) = v(x+1). A monotone periodic function is constant, and the unit translation then fixes its value to one. Monotone trajectories alone do not impose this restriction on velocity.

## Which extra duration would resolve a two-minute query?

Suppose instead that we know an additional **whole update map** at a duration α, for every relevant starting state. Assume the wet unit-time map is still exactly translation by one and the updates compose. For any positive integer n, compose the α map n times and subtract the integer part of nα from the resulting state. The result is the map at the fractional part of nα. Thus six three-minute updates followed by subtracting two state units recover the two-minute wet update exactly. Two six-minute updates and subtraction of one unit only recover the four-minute update.

More generally for α = p/q in lowest terms the accessible fractions are precisely the multiples of 1/q modulo one. A quarter is among them exactly when q is divisible by four. This is also necessary for a universal guarantee in this model class. Otherwise replace h by

    hσ,q(u) = u + σ sin(2πqu)/(8q).

It has the same derivative bounds and gives identical translations for both signs at all multiples of 1/q. When q is odd, the wet reading at a quarter from zero differs between signs. When q is twice an odd number, try a starting point that is not fixed by h. If the quarter map were uniquely determined, it would have to be translation by a quarter, because constant speed one is compatible. But this would require h(u+1/4) = h(u)+1/4 for all u, which fails at u = 1/(4q). The necessity concerns the full map. It does not imply that every individual contrast is ambiguous.

This recovery can amplify measurement error. Suppose two candidate wet maps differ by at most ε everywhere at duration α and all iterates of one are L-Lipschitz in the initial state, including the identity. Replacing the n calls one at a time bounds the recovered map difference by nLε. Each substitution is followed by an iterate of the Lipschitz flow. Subtracting the same integer leaves the difference unchanged. For our sinusoidal examples one may use L = (1 + π/4)/(1 − π/4), from the ratio of the two derivatives in the change of coordinate. The two-minute signed contrast with known dry translation then differs by at most 2nLε. This bound presumes the exact unit translation and uniform map accuracy. A few noisy trajectories cannot supply either guarantee.

This distinction matters for the [pond comparison](README.md). Moving an internal update within one fixed weather block tests consistency. Moving a weather boundary changes the forcing itself. Even zero drift on the first test cannot certify the second. These are invented readings and rates. No measured pond errors are attributed to this mechanism.

Run `python observations/test_aliasing.py` for the rational examples and an independent numerical integration of the scalar velocity.
