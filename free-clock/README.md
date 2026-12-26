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

## An example that a ten-second clock misses

Suppose a material changes at ages 4 s and 6 s and the two saved endpoints delay the trace by 0 s and 3 s. At wall time 0 both endpoints are before either change. At 10 s they have both passed both changes. At 6 s one endpoint is at age 6 and has made both changes. The other is at age 3 and has made neither. A sample taken at 6 s can therefore see a third target between the endpoints.

If the longer delay were exactly 2 s, the younger endpoint at that instant would be at age 4. It would already include the first change. The endpoint difference would be one change and the condition would pass. The two cases explain the strict inequality in the time-window test. They are invented examples.

## A missed state in the cooling fixture

The [continuous-clock comparison](Results.md) needs 8,082 records for the common design, up from 2,218 in the [sampled design](../endpoint-replay/Results.md). Both minima refer to their respective one-change conditions. The peak radii agree to twelve decimal places. The increased cost buys a guarantee about when the display can be queried.

As a retrospective test, consider the first record of the sampled design. It contains all integer grid points from 0 through 400,000. To check this without reading its boundaries, evaluate the two raw bytes at grid points 0 and 400,000 at every sampled time in all three forecasts. Both bytes decrease or stay constant as initial heat increases. At each of these 2,163 comparisons the total decrease is at most one byte unit. Thus no coordinate can have changed twice by this point. The sampled greedy scan cannot put its first boundary earlier.

At −3 °C, 4,855.30 seconds after the save, the same record includes three distinct canonical symbols.

| Initial heat multiplied by 2³²−1 | Coverage byte | Frost byte |
| --- | --- | --- |
| 0 | 189 | 25 |
| 200,000 | 188 | 25 |
| 400,000 | 188 | 24 |

Run `python free-clock/check_hidden.py` to reproduce both parts with the original continuous simulator and independent decimal calculations. This example breaks the sampled one-change condition between ticks. It does not show that an observed shading error exceeded the global peak bound.

## What sets the first boundary?

The −3 °C branch limits the first interval of the common design. Extending its right endpoint by one grid step to 333,854 admits two changes together. Later in the heat range, the horizon can exclude a previously limiting event. A table covering all three branches can therefore need more records than the largest individual table even though each record uses only the most restrictive current bound.
