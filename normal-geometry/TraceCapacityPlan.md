# Can the spare liquid records preserve a full sequence of byte inputs?

The [joint event count](EventClock.md) gives a minimum for fixed threshold delays. Extend it to a complete sampled sequence of coverage and frost bytes under the [constructed cooling law](RestartPlan.md). This is a forecast-specific information bound for all H in [0,1], distinct from replay accuracy on two selected initial heats. Freeze before enumerating the real threshold order or reporting the count.

## Domain and outcome

Use the continuous model only, zero initial rime, identical known cold forcing, ten-second observations including zero through 7,200 seconds, and the two eight-bit codes computed from the predicted state. Do not include thickness, roughness, normals or a reference support signal. The output is the ordered trace of 721 byte pairs. No censoring after the last observation can affect this trace. Report counts separately for coverage, frost and their joint trace. The primary question is whether the joint count fits 45,247 liquid codes after reserving the [20,289 frozen records](HeatReserve.md). Compare exact integers, report surplus or shortfall and minimum fixed bit counts for liquid alone and liquid plus reserved frozen patterns. A failure rules out exact reconstruction of every such input trace from the reserved layout. It does not imply visible differences, and a success would not preserve heat under other forcing.

## Derivation

Let T(H) be the time to zero heat, ranging over [0,L]. For age u in seconds after freezing, set

    x = (5243/8500) u/3600
    r = 0.8 (1 − exp(−0.23 u/3600))
    c = smoothstep(x/1.25)
    f = 0.85 r smoothstep(x/1.6).

Set both inputs to zero for negative age. Each active threshold (i+1/2)/255 for i from 0 through 254 defines a delay d by equality. Use half ties upward. At observation time t the higher byte applies exactly when T ≤ t−d. Thus cuts are t−d in [0,L), with a singleton class if zero is a cut. Increasing T can only decrease each observed byte. Therefore one plus the number of distinct cuts is both necessary and sufficient. The count is for an arbitrary encoder with access to T at the save and a fixed decoder that knows the law. It charges no table or computation cost.

## Numerical safeguards

Bracket all reachable delays on [0,7200] using rational comparisons. Bound the exponential by alternating series at arguments in [0,0.46] and use exact rational smoothstep. Certify bounds on L by comparison of exp(bL/3600) with 1+b/(5243/8500), b = 41652/104650. Use outward bounds of width at most 10⁻¹⁰ seconds for each root. Refine if any interval overlaps a domain boundary or another cut. Stop and report unresolved if still ambiguous at 10⁻²⁵ seconds, unless exact equality is proved. Report the number of reachable delays per channel and a certified lower bound on the smallest joint spacing in seconds.

Independently evaluate the two packed traces in binary64 on representative countdowns between cuts. Check every adjacent class changes the predicted channel and timestamp by exactly the indicated amount, including multiple changes for any exact ties. Require a positive margin against ambiguous floating-point assignments or recompute those entries with certified arithmetic. Use bounded batches. Independently check counts by summing distinct transitions at each timestamp and accounting for any duplicates across timestamps. Before scoring run `python normal-geometry/test_trace_capacity.py` for horizon clipping, coincident changes and orientation on invented rational delays. Stop on unresolved disagreement.

Run `python normal-geometry/test_trace_enclosure.py` to check exponential bounds and monotone root isolation on invented inputs.
