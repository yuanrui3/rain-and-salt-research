# When can three surveyed lines share a single terrain change?

**Two of the 21 runs without a documented coverage flag exceed the 1% allowance at 64 bins.** The largest required per-reading adjustments are 3.888% of initial relief for T04 and 2.589% for T07. Both runs also exceed 2% at 32 and 128 bins. Among the six runs with documented partial coverage, none exceed 1% at 64 bins. Two others cannot be scored. T05 has two empty files and T26 has no processed lines.

We asked how well one vertical change in each horizontal bin could explain the three pairs of profiles across a wave flume. Each line can start at a different height. We allow any representative within its observed range, then compute the smallest extra adjustment to each endpoint needed to admit a shared change. For a run to exceed a threshold, just one supported bin must exceed it. The denominator is the initial vertical range in that run’s shared horizontal window.

## Coverage and sensitivity

The [plan](Plan.md) fixed the test before profile access. The [amendment](Empty.md) handled the two empty files after a failed schema check and before any scores. The shared windows retained 68,597 of 68,922 points in the 21 runs and 12,397 of 15,471 in the six partial runs. A retained point need not have support from the other five profiles in its bin. We computed a bound only where all six profiles contributed. All 27 eligible runs had at least one supported bin at each resolution.

| Coverage | Bins per run | Supported bins | Unsupported | Positive adjustment | Runs above 0.5% | Above 1% | Above 2% |
|---|---:|---:|---:|---:|---:|---:|---:|
| Unflagged | 64 | 1,064 | 280 | 71 | 6 | 2 | 2 |
| Unflagged | 32 | 616 | 56 | 62 | 3 | 2 | 2 |
| Unflagged | 128 | 1,944 | 744 | 347 | 11 | 4 | 2 |
| Partial | 64 | 254 | 130 | 34 | 1 | 0 | 0 |
| Partial | 32 | 156 | 36 | 26 | 3 | 0 | 0 |
| Partial | 128 | 470 | 298 | 170 | 4 | 2 | 1 |

For T04 the first maximizing bins are 1, 3 and 7 at 32, 64 and 128 bins respectively, counting from zero. The conflicting lines are 3 and 2. For T07 they are bins 2, 5 and 11, with lines 2 and 3. Each sequence follows one nested part of the shared window. The additional runs above 1% at 128 bins are T12 and T27 in the first group and T22 and T24 in the partial group. The [nested-grid check](Nesting.md) explains why a finer subdivision can both expose conflicts and lose coverage. Bins are not independent experiments.

## What this says about a terrain update

Reusing a single change across several lines has a measurable limit even when that change can be selected after seeing the end state. For a cheap terrain approximation, this test can flag places to inspect before allocating more spatial detail. The two large conflicts occur near the low-coordinate end of their windows. Check the underlying returns there before attributing them to actual sand movement.

The [scale screen](Schema.md) found heights above the nominal crest. The [registration audit](Registration.md) found conflicting offsets. The calculation tolerates a shared translation, but a relative shift, occlusion or a non-sand return could still create a conflict. A small bound merely shows compatibility with the observed ranges. These scans alone cannot establish forecast skill, perceptual quality, sediment conservation or stability under different time steps.

## Reproduction

Derived from the processed profiles of [Conti, Splinter and Turner, Zenodo v1](https://doi.org/10.5281/zenodo.15718380), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We redistribute derived counts, bounds and limiting labels only. [All runs](bounds.txt) retain exact ratios. The original measurements are external.

With assertions enabled, run `python dune/test_summary.py` and `python dune/summary.py`. Compare the latter with [the totals](results.txt). This offline check recounts the derived report. To repeat the measurement using the pinned archive 4.1, run these commands from the repository root. Check the first output against the [schema screen](Schema.md) before continuing.

```sh
python dune/inspect_source.py --schema-only < profiles.zip
python dune/amended.py --source < profiles.zip | cmp - dune/bounds.txt
```

The second command checks membership by an independent sorted-edge calculation, verifies feasibility and the limiting pair, and compares the derived text byte for byte.
