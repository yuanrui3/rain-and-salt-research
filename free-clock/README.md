# What if the player comes back between ticks?

A table can separate changes seen every ten seconds and miss two transitions during the rest of the interval. Here we ask for a stronger property. At any real observation time in a fixed horizon, the two endpoint replays for one stored interval must cross at most one change of the canonical material. This is a sufficient condition on replay endpoints. It includes both boundaries even when a boundary belongs to the previous record.

## A sliding time window

Fix one constant forecast. Its canonical material history as a function of age has distinct change times

    0 < s₁ < … < sₖ < H.

At equality the new symbol is active. Group simultaneous changes and discard raw changes that leave the canonical symbol unchanged. Assume the initial symbol persists for all nonpositive ages. Heat h postpones the entire trace by a continuous strictly increasing delay D(h) with D(0) = 0. At wall time t and closed interval [l,r], the endpoint ages span

    [t − D(r), t − D(l)].

The relevant events lie in (t − D(r), t − D(l)]. A change exactly at the younger endpoint is already present at both endpoints. Two successive events sᵢ and sᵢ₊₁ coexist in this half-open window for some t in [0,H] precisely when

    sᵢ₊₁ + D(l) ≤ H   and   D(r) − D(l) > sᵢ₊₁ − sᵢ.

Necessity follows by subtracting the window inequalities. For sufficiency choose t = sᵢ₊₁ + D(l). In particular, a delay spread equal to the gap is safe. A later event first visible exactly at the horizon still counts.

Let g(l) be the minimum gap between consecutive events whose later event satisfies the first inequality. With no eligible pair, set g(l) to infinity. The closed endpoint requirement for **all** real times is now just D(r) − D(l) ≤ g(l). A global minimum gap over the entire trace may waste records where the closest pair can no longer occur before the horizon.

## One table for multiple futures

For the constant-cooling law, D(h) = 3600 log(1 + b h/a)/b seconds with positive a and b. The greatest continuous right endpoint allowed by one branch is

    min(1, ((a + b l) exp(b g(l)/3600) − a)/b).

Take the smallest cap over the possible forecasts and round down to the grid. Both D(l) and g(l) are nondecreasing. Every suffix of a valid interval is also valid. Starting at zero and repeatedly taking the furthest feasible grid point therefore minimizes the number of records. After j steps the greedy boundary is at least as far as any feasible j-step boundary by induction. If the next elementary cell fails, no table on that grid meets this condition. A failure here does not disprove the existence of a more general display decoder.

## What is actually optimal?

For any transition strictly before the horizon, choose an interior heat h in the first grid cell small enough that t = sᵢ + D(h) lies in the horizon. At that time the two sides of h require the adjacent symbols, with the same record. Thus the largest two-target display radius over all transitions and sites is unavoidable. The observer is allowed to choose a different real time to witness each transition. This lower bound is independent of the clock used in the earlier sampled study.

If the closed endpoint condition holds, every possible target matches one of the two endpoint symbols at that time. A unit-vector bisector for each oriented normal and a scalar midpoint for roughness attain the bound on every differing pair. This proves the minimax display error in this setting. It does not identify the physical history for a subsequent action or prove that the record count is necessary for this error. Canonical fields must be fixed per symbol for this argument.

The condition has deliberately sharp limits. It uses a pure time translation, a fixed horizon, a finite event list and a forecast-independent save. A later weather change or action that changes the shape of the trace requires a separate analysis. The statement excludes a transition exactly at H, which would require a separate boundary case for the lower bound.
