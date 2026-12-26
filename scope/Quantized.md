# How close is the frost signal to a rounding threshold?

A small continuous input error can change the rendered material. Place one history’s direct input ε below a rounding threshold. Keep its early value there and put its late value ε above the threshold. Leave the other history fixed. The input RMS over four equally weighted cells is ε, yet the change in the history contrast equals the full jump between the adjacent outputs. For a nonzero jump, no finite proportional bound works uniformly as ε tends to zero.

The [smooth material analysis](../penalties/Curvature.md) bounds rounding with an additive term. When a particular direct input is known, the following calculation gives a proportional bound that depends on its location.

## One input at one registered site

For x in [0,1] set q(x) = floor(Nx + 1/2), with N = 255 for a byte. Let F(k) be the scalar or vector material output at code k. Hold coverage and all other inputs fixed. Write d(x,k) for the distance from x to the closed interval [(k−1/2)/N, (k+1/2)/N] clipped to [0,1]. Define

    K(x) = max over k ≠ q(x) of ‖F(k) − F(q(x))‖ / d(x,k).

Use zero for 0/0 and infinity for a positive numerator at zero distance. K(x) is the least constant satisfying ‖F(q(y)) − F(q(x))‖ ≤ K(x)|y−x| for every y. The numerator is constant within each code interval. Its closest endpoint can be approached from inside even when the endpoint itself rounds to a different code. This proves the formula and explains why the closure matters.

For example, take N = 2, outputs (0, 1, 0) and x = 1/2. The nearest threshold is 1/4 away and K = 4. At x = 1/4, K is infinite because approaching from below changes the output. If the first two outputs instead coincide, that boundary contributes zero.

## Four cells

Use the [matched composition notation](Composition.md). Each history has one direct input, shared by its early and late cells. Let L = Σ wᵢ|yᵢ−xᵢ|² for positive weights summing to one. The signed contrast change Δ has signs (−1, +1, +1, −1). With finite constants, the triangle inequality followed by weighted Cauchy–Schwarz gives

    ‖Δ‖² ≤ (Σ K(xᵢ)² / wᵢ) L.

A tighter calculation for small codebooks takes the maximum over all four-code tuples of

    ‖Σ sᵢ Fᵢ(kᵢ)‖² / Σ wᵢ d(xᵢ,kᵢ)².

The same zero conventions apply. This is the least squared factor when each cell may vary independently. Direct outputs cancel because the decoder is fixed within each history. In any tuple the numerator is constant and the denominator approaches its infimum by taking each input toward its nearest interval point. These choices need not be jointly reachable by a physical simulator.

For the (0, 1, 0) example, set all four direct inputs to 1/2 and all weights to 1/4. The first squared factor is 256. The exact factor is 128. Changing m outputs costs at least m/64 and the contrast magnitude cannot exceed min(m, 2). Taking the first and fourth inputs to 3/4 attains the maximum with m = 2.

Run `python scope/test_quantized.py` for exact small examples. Four full bytes would require 256⁴ tuples by direct enumeration. A [scalar envelope calculation](Scalar.md) avoids this enumeration for roughness. The first bound needs only one scan per distinct anchor and decoder. Neither calculation estimates human visibility or accounts for changes in a second input such as predicted coverage.
