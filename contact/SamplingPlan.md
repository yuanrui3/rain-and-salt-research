# Can intermittent observations distinguish unloading from release?

The [pilot](PilotResults.md) contains 103 brief load interruptions before the last loaded interval. We already know their timing and that sustained clearance starts at tick 1507. This retrospective diagnostic freezes the sampling rules before scoring phase counts. It uses the existing nonpublic records without new simulations. It tests what a sparse log retains, not how a coarser solver behaves.

## Fixed subsets and decisions

Use the [frozen definitions](PilotPlan.md) on all 4000 ticks in each of the four branches. Sample ticks p, p + k, … below 4000 for every integer phase 0 ≤ p < k. Use k = 1, 8, 9, 10, 16, 17, 33 and 50 ms. The adjacent 8, 9 and 10 ms intervals deliberately probe the known nine-tick interruption spacing. No assumption that these are actual frame rates. The primary interval is 16 ms. Do not append the end tick or expose the actuator command to a sampling rule.

A run is eligible for a release estimate only after a sampled loaded tick. Compare three rules.

1. First later sampled unloaded tick.
2. First later sampled tick with at least 100 µm pre-step clearance, no manifold and reaction at most 0.00001 N.
3. First tick of the final uninterrupted sampled stretch satisfying rule 2, requiring at least three samples. This is retrospective, with the first tick backdated. It cannot certify what happened between observations.

If no estimate is possible, report missing. Neither miss may produce an estimate. Count early estimates relative to the first tick of full-record sustained clearance, exact estimates, delayed estimates and missing phases. Report the maximum delay among non-early estimates when available. Report how many phases captured an unloaded tick strictly between two sampled loaded ticks. Count each phase once. Compare both hit policies exactly and report one set of results only if identical. Never count capacities as independent trials.

Primary question: does rule 2 yield fewer early releases than rule 1 at 16 ms, without more missing estimates? Require both conditions. Report failures. All other contrasts are descriptive. The first unloaded tick may follow the last loaded tick yet still precede clearance. Tabulate early estimates at or before the last loaded tick separately from those after it.

## Checks and limitations

Reconstruct dense clearance by scanning backwards independent of stored labels. Verify the k = 1 result and the four dense branches against the pilot summary. Compare every estimate with a second implementation using sets of sample indices. Check counts sum to k and every dense tick occurs in exactly one phase per interval. Stop interpretation on disagreement. Use synthetic fixtures for rebound, unloaded contact without clearance, an unobserved contact, and short follow-up. No claim about observed human play, physical release between ticks or real sensor accuracy.
