# What can a single trajectory reveal?

**Six sites need two moves if any one site may be missing.** At the start and after each of two upward ticks, read the signed roughness difference at sites 0, 1, 4, 7, 11 and 13. Any five of these time series distinguish all 33 possible past displacements. No choice of six sites achieves that in one move.

The earlier [fault calculation](Fault.md) allowed the reader to ask about every alternative up to a one-tick horizon. Six sites then sufficed. Both experiments use three readings per site in this example. The earlier queries ask about a downward tick, a wait and an upward tick from the same initial state. The single trajectory visits offsets 0, 1 and 2 in order. It needs no reset.

## Shortest paths under a site budget

The [plan](OnePathPlan.md) uses the same eight-bit neural table at each of the 16 registered positions as the [interior example](Interior.md). The two starting depths are 128 and 127. After 16 shared past ticks, the displacement can be any integer from −16 through 16. We must identify it exactly. Sites and moves are chosen before seeing the answers. Each unaffected site returns exact contrasts. The moves are known.

A lost site stays missing for the entire observation. A wrong site can return any time series and its identity is unknown. Site indices start at zero. Read the initial contrast even for a zero-move path. The direction column applies to every move in its row. An unavailable result means no path of up to 16 ticks works. A budget is an upper limit, so a path listed for several budgets can leave some sites unused.

| Fault | Site budget | Minimum moves | Direction | Example sites |
|---|---:|---:|---|---|
| None | 1 | Unavailable | – | – |
| None | 2 | 6 | Up | 13, 15 |
| None | 3 | 3 | Up | 0, 4, 9 |
| None | 4–6 | 1 | Up | 4, 5, 11, 13 |
| None | 7–16 | 0 | – | 0, 4, 5, 7, 8, 13, 15 |
| Lost | 1–2 | Unavailable | – | – |
| Lost | 3 | 8 | Up | 1, 4, 13 |
| Lost | 4 | 5 | Up | 0, 4, 8, 11 |
| Lost | 5 | 3 | Up | 1, 2, 5, 7, 13 |
| Lost | 6 | 2 | Up | 0, 1, 4, 7, 11, 13 |
| Lost | 7–16 | 1 | Up | 0, 1, 2, 4, 5, 8, 11 |
| Wrong | 1–3 | Unavailable | – | – |
| Wrong | 4 | 10 | Down | 0, 1, 4, 13 |
| Wrong | 5 | 6 | Up | 4, 7, 11, 13, 15 |
| Wrong | 6 | 4 | Up | 0, 1, 4, 5, 7, 9 |
| Wrong | 7 | 3 | Up | 0, 1, 4, 5, 7, 8, 13 |
| Wrong | 8 | 2 | Up | 0, 1, 4, 5, 8, 10, 11, 13 |
| Wrong | 9 | 1 | Down | 0, 1, 2, 4, 5, 7, 11, 13, 14 |
| Wrong | 10–16 | 1 | Up | 0, 1, 2, 4, 5, 6, 7, 8, 11, 13 |

## Why the search includes turns

A unit-step path from zero reaching extrema −a and b visits every integer in between. No clipping occurs in the tested range. Revisiting an offset repeats the exact reading, so the set of offsets determines which time series differ. Reaching both extrema takes at least a + b + min(a,b) moves. Visiting the nearer extreme first achieves that bound. The examples happen to need only one direction, although the search also considers paths that turn.

For each interval, the [search](one_path.py) records the sites that distinguish each pair of candidate displacements. Every pair needs at least one distinguishing site without faults, two for one known erasure, and three for one unknown substitution. The [second check](test_one_path.py) enumerates reachable extrema one tick at a time. It compares projected time series and checks that all distinctions survive deleting one or two sites as required. A failed budget rules out smaller budgets on that path because additional sites cannot remove information.

Run `python -B contact/test_one_path.py`. This is a finite query model. It assumes a prescribed shared path and exact material tables. It does not establish what an observer can infer under uncontrolled weather.

An [observed walk](Passive.md) asks when the same six sites work without choosing the moves.
