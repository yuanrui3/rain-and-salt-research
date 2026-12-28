# Site 9 was specific to one surface instance

The [original grid](RingSubset.md) distinguished weather order at a 1% error allowance with four lamps. **None of the other 15 training instances did.** Adding the vertical lamp distinguished the histories in six of those 15. None of the six depended on site 9.

We kept all UV coordinates fixed and changed only the surface instance for each comparison. Each instance supplies its own surface wave phases. A comparison succeeds when no AB panel can coincide with a BA panel after allowing each its own gain and independent errors up to 1%. The six candidates per history vary the update schedule and the material source.

| Sites | Original instance, four lamps | Original instance, five lamps | Other 15, four lamps | Other 15, five lamps |
|---|---|---|---:|---:|
| All 16 | Yes | Yes | 0 | 6 |
| All except 9 | No | No | 0 | 6 |
| Only site 9 | No | Yes | 0 | 0 |

For the six additional instances that separated with five lamps, removing one site at a time identified different vulnerabilities.

| Instance | Each of these site removals lost separation |
|---:|---|
| 1 | 2, 15 |
| 2 | 7, 10 |
| 4 | 12, 14 |
| 6 | 0 |
| 12 | 3 |
| 13 | 5, 13 |

An indispensable site need not suffice by itself. No single site was indispensable across these six instances. Within every instance and lamp set a common observation at 1% still existed for all six versions of each history separately. When cross-history separation fails, some AB and BA candidates can agree. This does not require all twelve candidates to agree at once.

The [calculation](ring_phase.py) compared rational ratios of binary64 signals with an independent log-range test. It checked reversed UV traversal, subsets, added lamps and the original instance. The [full output](ring-phase.txt) includes every failure and the threshold for each of the three listed site sets. The final two rows count successes, common readings for each history and indispensable occurrences by site, excluding instance zero.

This [retrospective comparison](RingPhasePlan.md) uses training instances only. It tests sensitivity to phase on this grid, without measuring generalization to unseen materials or new weather.

[Sequential acquisition](RingSweep.md) tests the effect of moving the capture times while keeping the lamps and sites fixed.
