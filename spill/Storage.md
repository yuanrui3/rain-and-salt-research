# A full pond can hide a different downstream history

**A saved water level can be sufficient for the next local update and insufficient for the downstream scene.** A small example separates three things a time skip might retain. They are final storage, total overflow and the timing of that overflow.

## Same water level, different consequences

A pond holds 10 units. A positive event adds water. A negative event requests removal. Water above capacity spills immediately. A request beyond what is present goes unmet. Compare two sequences with 20 units of input and 20 of demand each, starting at 4.

| Events in order | Final volume | Spilled | Unmet |
|---|---:|---:|---:|
| +10, −10, +10, −10 | 0 | 4 | 0 |
| −10, +10, +10, −10 | 0 | 10 | 6 |

Both end empty **for every possible starting volume**. They have the same net input and the same final-volume map. A downstream observer collecting all overflow without further change can still distinguish the two. If a renderer uses that water to update a wet patch, an exact match at the pond alone cannot certify the patch.

This is a constructed bounded-storage example. [Papadantonakis et al., §III](https://nachiket.github.io/publications/sat-accum_trcomp-2009.pdf) describe associative composition for saturated accumulation. [Kruk et al.](https://arxiv.org/abs/0710.2977) give an explicit reflection map on a bounded interval. The following derivation tracks both boundary totals for discrete events. We make no priority claim for reflection or parallel composition.

## What five numbers retain

Let C > 0 be capacity. For initial storage x in [0,C], write F(x) for the final storage, S(x) for total spill and U(x) for unmet demand. One event of signed size q sends y to clamp(y+q, 0, C), adding max(y+q−C, 0) to S and max(−y−q, 0) to U. In particular

    F(x) + S(x) − U(x) = x + sum of signed events.

Actual water removed equals total demand minus U. Unmet demand is bookkeeping, never water added to the pond.

Save F(0), S(0), S(C), U(0), U(C). Set l = U(0) − U(C) and h = C − S(C) + S(0). Then 0 ≤ l ≤ h ≤ C, and

    F(x) = F(0) + clamp(x − l, 0, h − l)
    S(x) = S(0) + max(x − h, 0)
    U(x) = U(C) + max(l − x, 0).

To see why, start with the empty event list. Its live interval [l,h] is [0,C]. Inside that interval, increasing the start by one unit increases the endpoint by one unit. Below it the extra water reduces unmet demand. Above it the extra water becomes spill.

Appending an addition shifts the endpoint up until the cap clips it. Write a = F(0) before the addition. The new upper breakpoint is clamp(l+C−a−q, l, h). Only the upper part of the live interval can be lost. Its unit slope moves from the endpoint to cumulative spill. If even the smallest endpoint overflows, the whole interval collapses and a common spill is added. Appending a removal instead moves the lower breakpoint to clamp(l−a−q, l, h). The newly clipped interval acquires slope −1 in unmet demand. Already flat endpoint regions stay flat. This preserves the three formulas by induction. Evaluating the boundary totals at 0 and C gives the stated breakpoints.

To join adjacent blocks, pass the first block's endpoints at 0 and C through the second summary, adding the two spill totals and the two unmet totals for each start. Retain the same five numbers again. Since the summary reconstructs all three maps exactly and the entries are actual endpoint values of those maps, regrouping blocks gives identical summaries in exact arithmetic. Reordering the events generally does not. This is a sufficient representation, with no claim of minimality.

## Even the totals can fail

Use a second pond of capacity 10, initially empty. It receives upstream spills immediately. Start the first pond empty as well. Immediately after event 2, request 10 units from the second pond in both histories.

| Upstream events | Upstream spill at event 2 | Upstream spill at event 4 | Downstream final volume |
|---|---:|---:|---:|
| +10, +10, −10, +10, −10 | 10 | 0 | 0 |
| +10, −10, +10, +10, −10 | 0 | 10 | 10 |

![The first sequence supplies the second pond before the request, the other after it.](transfer.svg)

Both upstream summaries are identical for **all** starts x. They end at zero, spill x+10 and have no unmet upstream demand. The downstream request distinguishes them. Any deterministic predictor given just that summary, both initial volumes and the request must miss one downstream endpoint by at least 5. Splitting the upstream history at the request and transferring each block's spill before the next downstream action is exact for this example. It assumes instantaneous transfer, no return flow and no other intervening process.

More generally, suppose the receiving pond has capacity K and its own events are known before fast-forwarding. Between such events it receives only nonnegative transfers. Then min(K, min(K,y+a)+b) = min(K,y+a+b) for a,b ≥ 0. The total downstream overflow over this interval follows by conservation. Splitting at the receiving pond's own events therefore suffices to recover both endpoints and both water ledgers. If the player can choose a different action time after saving, [the information required can grow with the length of the storm](Queries.md).

The examples say nothing about actual rainfall, basin capacity, the travel time of runoff or the frequency of such sequences. Continuous evaporation that depends on surface area, changing outlets and interacting water levels require separate treatment. The relevant question for a skip is which quantities later processes read and when they read them.

## Reproduction

From the repository root run `python -B spill/test_storage.py`, `python -B spill/test_transfer.py` and `python -B spill/test_queries.py`. Regenerate the illustration with `python -B spill/figure.py`. Use one fixed capacity per pond throughout each replay.

The [block calculation](storage.py) is checked against [direct event replay](test_storage.py) on the 3,906 sequences of length zero through five over five signed inputs. We checked every split and eleven starts, plus a separate rational example. The [two-pond test](test_transfer.py) compares 6,075 combinations of initial conditions, weather and downstream actions, including overflow from the second pond. We used exact arithmetic. There is no performance or floating-point stability claim.
