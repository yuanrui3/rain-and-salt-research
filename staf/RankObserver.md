# Does the schedule reveal the answer?

No, in this synthetic experiment. The solver ran each weather order under **every** schedule. For each schedule, time, surface and material, one candidate has cold weather first and one has it second. Even with all four labels a deterministic rule without brightness readings can get only 480 of the 960 candidates right. The labels change how to interpret the readings.

We checked the mapping by rebuilding each panel directly from the acquisition states, verifying the scalar frost reference, rendering the named material and checking both linear error endpoints for all 64 positions. The schedule describes only the middle 40 minutes of common weather. Both one-hour spells before it and the final observation interval use continuous evolution.

A simulator that assigns schedules based on the underlying history could leak the answer. As a check we changed the metadata table alone, forcing the one-step label on every BA row. A metadata-only classifier could now get 800 right. Including the history itself gave 960. Neither change was used to score the original images.

## How many candidates can one decision rule protect?

A candidate is protected if the rule always returns its weather order, across all allowed gains and errors for that candidate. We used the [same seven bytes](RankGraph.md). When gain is supplied the rule can use its exact value. Otherwise the rule knows only that one gain between 0.999 and 1.001 applies throughout the panel.

| Gain supplied | Context supplied | Ambiguous pairs | AB candidates involved | BA candidates involved | Maximum protected out of 960 |
|---|---|---:|---:|---:|---:|
| Yes | None | 1,396 | 69 | 108 | 909 |
| Yes | One-step flag | 0 | 0 | 0 | 960 |
| Yes | Schedule | 0 | 0 | 0 | 960 |
| Yes | Time | 268 | 69 | 52 | 915 |
| No | None | 1,562 | 69 | 115 | 909 |
| No | One-step flag | 10 | 5 | 2 | 958 |
| No | Schedule | 0 | 0 | 0 | 960 |
| No | Time | 302 | 69 | 61 | 911 |

The ten ambiguous pairs with a flag and unknown gain involve just two BA candidates. Giving AB priority whenever both explanations fit protects the other 958 candidates. Two disjoint conflicting pairs prove no rule can guarantee more.

More generally, draw an edge when opposite histories can give the same record, including any supplied metadata. Every edge must lose at least one endpoint from the protected set. A matching of disjoint edges bounds that loss from below. Removing a vertex cover of the same size achieves it. Classify a record by a remaining candidate that can produce it, breaking ties between candidates of the same history arbitrarily. If none remains, return a fixed default. No two remaining candidates with different histories can both explain a record.

The [implementation](rank_observer.py) verifies both certificates, compares two gain checks and constructs common observations for every edge. The [plan](RankObserverPlan.md) and [report](rank-observer.txt) concern candidate guarantees. They assign no probabilities to observations and give no accuracy estimate on new data.

[What happens if the generating material is missing?](RankTransfer.md)
