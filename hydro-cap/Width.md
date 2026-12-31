# An exact worst-case error for a 23-number runoff forecast

Consider the [hourly runoff function](Runoff.md) over 24 hours. Suppose first we compress the weather into 23 real numbers by a continuous map. Only then does a decoder receive the starting soil excess x. How much total runoff error is unavoidable?

For the restricted family below, the **smallest possible worst-case absolute error** is

    ρ (1−r) r²² / 2 ≈ 0.006193 mm,
    where ρ = 0.95 mm and r = exp(−1/48).

The lower bound permits any deterministic decoder, including one that is discontinuous. The matching construction has a continuous decoder. The error is small. It concerns how many real coordinates are necessary for this accuracy, without accounting for the precision of those coordinates. It provides no lower bound on file sizes or practical runtime.

## Domain and prior method

Let Tᵢ = cᵢ + vᵢ with cᵢ = C−2i, C = 59.4 mm and |vᵢ| ≤ ρ. These 24 disjoint threshold bands lie inside (0,C). The first input ranges from 1.05 to 2.95 mm. Subsequent inputs equal C(1−r) plus r^(i−1) times a difference between 0.1 and 3.9 mm. All fall between zero and 10 mm. The input vector is an affine function of v.

We use the [Borsuk–Ulam theorem](https://math.hmc.edu/funfacts/borsuk-ulam-theorem/). The use of continuous parameter selection in nonlinear approximation has a long history, including [DeVore, Howard and Micchelli](https://doi.org/10.1007/BF01171759). Our calculation specializes this method to a family of moving runoff thresholds. We have not established novelty.

## Lower bound from 25 fixed queries

Map the unit sphere in 24-dimensional space to the boundary of the perturbation cube by v = ρ u / maxᵢ|uᵢ|. This continuous mapping preserves opposite points. Compose it with the input transformation and the encoder. By Borsuk–Ulam there is a pair v and −v that receives the same code. Some coordinate i has |vᵢ| = ρ.

Use xⱼ = C−2j−1 for j = 0,…,24. For the two runoff functions let Δ(x) be their difference. Between xᵢ and xᵢ₋₁ only corner i changes its contribution to Δ. Other corners are either active at both ends for both forecasts, or inactive throughout. Hence

    |Δ(xᵢ₋₁) − Δ(xᵢ)| = 2ρ λᵢ.

At least one of those two queries has |Δ| ≥ ρ λᵢ. A decoder receiving the same code and query makes an error of at least half that separation on one of the two forecasts. The smallest slope change is λ₂₃ = (1−r) r²². This proves the bound even if the only permitted starting states are those 25 fixed queries. They are mathematical initial conditions, not a claim that each is reachable in the game.

## A matching encoder on the entire interval

Keep T₁ through T₂₂ and one more scalar

    m = T₂₄ + λ₂₃ (T₂₃ − c₂₃)/(2λ₂₄).

Decode the last two corners as c₂₃ and m. Use the exact runoff formula with these decoded corners. Let δ = T₂₃ − c₂₃. Shifting corner 24 creates an absolute error at most λ₂₃ |δ| / 2, and the signed error (decoded minus true) becomes −λ₂₃ δ / 2 above both locations of corner 24.

Both locations of corner 24 lie below both locations of corner 23. Indeed the extra shift is bounded by ρ(1−r)/(2r), less than 0.011 mm, while the bands are separated by 0.1 mm. When corner 23 starts contributing error, the corner 24 error has therefore already reached its constant value. The corner 23 error moves monotonically from zero to λ₂₃ δ. Their sum stays between −λ₂₃ |δ| / 2 and +λ₂₃ |δ| / 2. The other 22 terms are exact.

The displayed upper bound holds for every x in [0,C]. Together with the lower bound on the 25 queries, it proves equality for either query domain. The decoder approximates a runoff function. Its reconstructed thresholds need not belong to the original cube. Requiring a representative from the same restricted family would pose a different question.

## A pair attaining the bound for this encoder

Set the first 22 perturbations to zero. Set v₂₃ to +ρ in one forecast and −ρ in the other, and v₂₄ = −λ₂₃ v₂₃/(2λ₂₄) in each. Both compressed vectors are the center code. At x₂₃ = C−47 the last corner is active and the penultimate one is inactive in both forecasts. Their runoff values differ by ρ λ₂₃. This gives equality for the proposed decoder at a specified query. The pair witnesses its worst case. The argument for all other continuous encoders still needs the topological step.

[Scalar enclosure](constants.py) bounds the stated constant by alternating series. The [numerical check design](CheckPlan.md) gives the separate transfer and inversion controls. Algebraic derivation and finite numerical checks serve different purposes.

## Limits

The [extension](WidthPlan.md) assumes a fixed duration, constant coefficients, a continuous encoder on the entire specified family and no information about the initial state at encoding. It does not constrain a model with direct access to weather at decoding, an encoder conditioned on the starting state, or arbitrary discontinuous compression. No fitted-network or field data are used.
