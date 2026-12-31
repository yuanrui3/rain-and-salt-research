# Three numbers for a fixed endpoint

The [three point samples](Sensors.md) discard timing information. For the particular linear equations in H1 there is a way to keep exactly what the end of a time skip needs. The distinction is what each number measures.

## Sufficient input summaries

For known duration T > 0, let a = 1/48 and b = 1/840 in inverse hours. For k in {0,a,b}, define

    I(k) = ∫₀ᵀ exp(−k(T−s)) u(s) ds.

These three depths in millimetres are total net input and two differently discounted input totals. Let X measure soil water above the recharge threshold, G groundwater and Q cumulative release. Given their initial values, write P(k) = exp(−kT) X₀ + I(k). The terminal quantities are

    X = P(a)
    G = exp(−bT) G₀ + a/(a−b) [P(b) − P(a)]
    Q = Q₀ + X₀ + G₀ + I(0) − X − G.

The first equation follows from the integrating factor. Substitution into the groundwater equation and integration gives the second. Summing the three balance equations gives the last. This calculation requires the input history or a source that can provide these integrals. Three instantaneous observations do not give them in general.

A block followed by another block of duration D combines by

    I_combined(k) = exp(−kD) I_first(k) + I_second(k).

The result is associative because the successive decay factors multiply. A zero-duration block has zero depths and leaves all summaries unchanged. Two unequal constant rates L and R over equal positive durations Δ have the same total input in either order. Their discounted totals in order LR minus order RL differ by (R−L)(1−exp(−kΔ))²/k for k > 0.

## Why two linear measurements cannot suffice

Restrict attention to three consecutive equal-duration constant-rate intervals, allowing independent small changes around a positive interior input. For each k the row mapping the rates to I(k) is a positive factor times

    [r², r, 1],    r = exp(−kΔ).

The three distinct r values give an invertible Vandermonde matrix. The terminal quantities determine I(a) from X, then I(b) from G, then I(0) from the total. Any two linear input measurements have a nonzero null direction on this three-dimensional subspace. A sufficiently small perturbation along it leaves the measurements unchanged and changes at least one terminal quantity. No decoder, even a nonlinear one, can restore the missing information for every such input.

The count includes total net input. If that total is already supplied exactly, two additional weighted totals suffice. If only terminal soil and groundwater matter, I(0) is unnecessary. The claim concerns exact reconstruction from linear input measurements at fixed duration and coefficients. It is not a lower bound on file size, neural parameter count or runtime.

## The same three numbers can hide an earlier outing

Use four six-hour intervals. Write r = exp(−6a), s = exp(−6b). Let v be the descending coefficients of

    (x−1)(x−r)(x−s) = x³ − (1+r+s)x² + (r+s+rs)x − rs.

Choose rates 1/2 + vᵢ/8 for the first history and 1/2 − vᵢ/8 for the second. Both stay in [0,1] since every coefficient has magnitude at most three. Each delivers 12 mm. The difference in each of the three summaries is proportional to the polynomial evaluated at its corresponding root. All three vanish. At hour six, however, the soil excess difference is (1−r)/(4a) mm, strictly positive. Even an exact day-end state does not determine the state at an earlier photo stop.

For a route with known stops, retain summaries through each relevant observation time or compose shorter blocks up to that time. Do not give a noon predictor information from the rest of the day. The linear construction ceases to be an exact solver when thresholds, saturation, moving shorelines or state-dependent forcing intervene.
