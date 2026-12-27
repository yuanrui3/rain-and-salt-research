# How much memory does a short recovery window need?

With an eight-bit depth and at most one unit of loading or recovery per tick, **16 ticks need just 10 bits to describe their effect on every starting depth**. There are 525 possible updates. One byte cannot always distinguish them. The [unrestricted count](RecoveryWindow.md) needs 23 bits. This difference comes from limiting how far the site can move during the skip.

This is an invented integer model. Each tick adds −1, 0 or +1 then clips to [0,N]. Both encoder and decoder know N and the length B. Zero ticks can pad a shorter sequence. The encoder sees all changes and the decoder may be given any starting depth. The changes are prescribed independently of that depth. The [isolated contact pilot](PilotResults.md) uses a different law with no recovery. Its tick durations do not calibrate this example.

If the reader only needs [the difference between two depths](BudgetContrast.md), the required bits also depend on how much future motion the reader can request.

## The shortest path to a given update

The existing [transfer](recovery_window.py) represents an update by

    f(x) = l + min(w, max(0, x − s)).

For positive width w set r = N − w. Both s and l lie between 0 and r. Take the running sum of steps before clipping, including the starting sum zero. Call the minimum m, maximum M and final sum z. Until the range reaches N, the transfer has

    s = −m,    w = N − (M − m),    l = z − m.

To see this, starts between −m and N − M never need clipping. Below that interval the path reaches zero at a minimum, merging with the lower endpoint. Above it the path reaches the cap at a maximum, merging with the upper endpoint. At range N all starts merge and can never separate.

A nonconstant update therefore requires a walk from zero to l − s visiting both −s and r − s. Visiting the minimum first takes at least s + r + (r − l) steps. Visiting the maximum first takes at least (r − s) + r + l. Walking directly between the three waypoints attains either bound. The minimum cost is **2r − |s − l|**.

For a constant output l the first merger of all starts requires at least N steps and occurs at a boundary. Reaching l then takes at least its distance from the nearer boundary. Driving all starts to that boundary first attains **N + min(l, N − l)** steps, including the trivial cap N = 0.

## Counting and merging

The reachable constants occupy the two ends of the output interval. Count them once, even where the ranges overlap. For each r from 0 through min(B,N − 1) count pairs (s,l) in the square from 0 through r with |s − l| ≥ 2r − B. For 2r ≤ B the whole square contributes (r + 1)². Otherwise two triangles contribute (B − r + 1)(B − r + 2).

| B ticks | Distinct updates at N = 255 | Fixed-width bits |
|---:|---:|---:|
| 0 | 1 | 0 |
| 1 | 3 | 2 |
| 8 | 95 | 7 |
| 9 | 125 | 7 |
| 10 | 161 | 8 |
| 16 | 525 | 10 |
| 17 | 615 | 10 |
| 33 | 3,723 | 12 |
| 50 | 12,051 | 14 |
| 255 | 1,422,784 | 21 |
| 510 | 5,559,936 | 23 |
| 4,000 | 5,559,936 | 23 |

Distinct functions disagree at some starting depth, so an exact decoder must distinguish all of them. The [codec](budget_codec.py) lists constants alternately from the ends, followed by increasing r. Full squares use row order. The two triangles are read by decreasing absolute difference, interleaving the two signs. The decoder can merge two adjacent records by composing their functions in time order and encoding with the sum of their lengths. A merged record loses the intermediate state. The bit counts exclude metadata, byte padding and lookup costs. When the starting depth is already known and only the final depth matters, storing that depth directly takes at most eight bits.

Run `python -B contact/test_budget.py` and `python -B contact/test_budget_codec.py`. An independent breadth-first search uses explicit tables on every starting depth for caps 0 through 12. It checks the [cost and witness](budget.py) for every reachable update and every count through two ticks beyond saturation. The codec checks labels against those tables and ordered merges for caps through four and lengths through five per input. At cap 255 the test also builds all reachable maps directly through 17 ticks and compares all 84,447 ordered merges across the 17 possible splits of 16 ticks.
