# How much error comes from saving heat rather than a forecast?

A two-byte cell can [reserve 45,247 values for liquid heat](../normal-geometry/HeatReserve.md). An encoder that knows the future can instead group [entire sequences of material inputs](../normal-geometry/EffectiveTraceResults.md). Which guarantee does the simpler heat record lose when evaluated on the same forecast?

The [protocol](Plan.md) measures errors after one save over a continuous interval of initial heat. It keeps all 721 observations. The input trace counts apply to a synthetic pond with zero initial rime. The neural decoder uses the same 16 registered sites for every time and heat. The analysis uses no engine data, new fitting or perceptual threshold.

[Saving before the weather is known](../forecast-branch/README.md) extends the question to three possible forecasts.

## Reusable interfaces

All dependencies are in the sibling `normal-geometry` directory. Put it on the Python search path for these imports. The planned implementation can stream changes rather than retaining full trajectories for every heat.

* `trace_capacity_score.isolate(Fraction(1,10**11))` returns an enclosure of the maximum countdown and two lists of delay enclosures. `partition(limit,roots,range(0,7201,10))` returns ordered (lower,upper,events) groups. Each event (time index, channel, j) decreases byte j+1 to j at that timestamp when crossing to the right. Coverage is channel 0 and frost channel 1.
* `trace_capacity_audit.packed(t)` returns two bytes per observation in an array of shape (len(t),721,2) for a NumPy vector of countdowns in seconds. It rejects inputs too close to half-byte thresholds. Use batches of at most 128.
* `effective_trace.symbol(j,f)` returns the grouped pair. Zero frost or coverage at most 10 gives (0,0). Otherwise the symbol is (min(j,240),f). `effective_trace_audit.lookup()` independently maps the integer 256j+f to a class label.
* `state_replay_score.material(f,g,path)` accepts frost bytes divided by 255, coverage supports from `state_replay.support(int(j))`, and 'First' or 'Second'. For a one-dimensional vector of pairs it returns normals of shape (pairs,16,3) and roughness of shape (pairs,16). Use only the small set of reached byte pairs.

## Certifying the heat partition

The inverse countdown needs an exponential at each difference between a sample time t and a delay d. We enclose exp(bt/3600) and exp(bd/3600) separately, then divide positive intervals. This reuses the calculation at each timestamp and delay and preserves a rational bound when the two times nearly coincide. Rounding the lower bound down and the upper bound up keeps denominators small. A cut strictly inside a half-bin cannot coincide with a bin edge or midpoint. If any bracket touches a half-bin boundary, the certificate rejects it.

Run `python heat-replay/test_bounds.py` for near cancellation, tied event groups and reversed cuts. The checks use invented inputs. Run `python normal-geometry/check_trace_claims.py` to compare the earlier trace, schedule and mismatch reports with the working paper and guide.

## Reproducing the comparison

Run `python heat-replay/score_heat.py` to reproduce the [complete results](Results.md). The main calculation follows byte changes in heat order and compares each trace to its bin midpoint. A second calculation packs all 721 timestamps directly at an interior heat in each interval and at the decoded heat. The two paths must agree on which times changed and on both grouped input pairs at those times. Both material evaluators check the largest errors over the registered sites.

An additional [integration check](Midpoint.md) sums lengths for each timestamp in each bin, independently of the histogram. This check was added after the initial score. The optimality discussion there is conditional on the specified bin partition and loss.

The average and the worst case answer different questions. The mean counts changed observations over uniformly weighted heat. The worst case includes very short heat intervals. Neither determines the probability that a player notices an error.
