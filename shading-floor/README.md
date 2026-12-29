# Can a more accurate save improve the largest shading error?

A pond can miss one extra timestamp when a boundary moves only a tiny amount. Yet the largest normal and roughness errors were identical to twelve decimal places in the [fixed rounding experiment](../finite-save/Results.md). The [new protocol](Plan.md) asks whether a [grid-constrained table](../grid-cover/README.md) can do any better on peak shading magnitude.

## The local question

Suppose a transition changes a registered roughness value from 0.30 to 0.40. Both sides are in one indivisible input cell. The decoder must answer both with the same value.

* Returning 0.30 or 0.40 makes the larger error 0.10.
* If 0.35 is possible, it reduces the larger error to 0.05.
* A midpoint that exists at one site might be incompatible with the other sites. The whole field must be reachable together.

For normals, even the midpoint of two unit vectors need not have unit length. We therefore compare a general half-distance bound with a search through the fields actually reachable at that time. This example is invented. No measurement of shading on the optimized table enters the protocol.

## Can almost every site suffice?

Even checking every group of 15 out of 16 sites can underestimate the required error by a factor of two if each group chooses its own field. Consider a synthetic support with two consecutive targets, all zero and all one. Include 16 other fields. Each is 0.5 everywhere except at a different single site where it equals one. On omitting any one site, the field with its exception there attains error 0.5. On the full set, every candidate has error one against at least one target.

This factor is sharp for unrestricted finite supports containing both targets. Let D be the greatest target separation at any site, measured by absolute difference or normal chord. Some group retains a site attaining D. The triangle inequality forces that group's error to be at least D/2. Using the first target everywhere gives full error at most D. If D is zero, both errors vanish.

This is an example about the support available to the decoder. It does not assert that the frost model produces these fields. The [synthetic test](test_floor.py) also varies the exceptional value between 0.5 and one. To certify that a proposed error is achievable, one field must meet it at every site.

## Why a local calculation can constrain a whole table

For any save code assigned to both sides, its prediction at the changing observation has to serve both targets. Allowing the decoder to choose a different center field for each observation gives it more freedom than restoring a single heat. If even this relaxed problem incurs error at least E for one transition, then every common-heat table on that grid incurs a peak error at least E. Maximizing over transitions collects the strongest of these bounds. A gap between this lower bound and a tested table does not show that any better table exists.

The grid coincidence check is essential. A transition exactly on a storage boundary can have different predictions on its two sides. This analysis requires a verified absence of those coincidences. It also requires the input to the encoder to be real heat before the table lookup.

## A case where the lower bound is loose

Let a single observation move through roughness values 0, 0.25, 0.50 and 0.75 inside one indivisible cell. Any adjacent pair can be covered by one of its endpoints with maximum error 0.25. One center for the whole cell incurs at least 0.50 if it must be a reachable value. Checking each adjacent pair independently discards this joint constraint.

The opposite problem occurs when a change lies exactly on a grid boundary. Two records can then restore the values on opposite sides exactly, even though the two-point bound for one record would be positive. The study therefore verifies that no reference transition falls on a grid boundary.

## Controls

Run `python shading-floor/test_bounds.py`, `python shading-floor/test_floor.py`, `python shading-floor/test_extrema.py` and `python shading-floor/test_audit_floor.py`. The last test cross-checks candidate minima by scalar site distances on invented fields and recovers attainable symbols by reversing simultaneous raw changes together.

## Reading the bounds

The [results](Results.md) give each channel its own comparison. The forecasts that maximize the bounds and the measured error can differ. For a pooled gap, first maximize each column, then subtract. A pooled match does not imply agreement within every forecast. Each first witness names a transition or a segment in its own forecast. These indices refer to different partitions.

The test in `test_history_oracle.py` checks 180 small synthetic histories. It visits every transition and record boundary and samples their interiors. It computes the peak directly from those samples, checks both lower bounds and replays the reported witnesses.

The measurements use an oriented unit normal at each of 16 sites. A chord of length d corresponds to an angular separation of 2 arcsin(d/2). Roughness uses an absolute difference on the unit interval. There is no common scale for these numbers. The experiment does not average them or treat them as visible differences.

An alternative [display protocol](../endpoint-replay/Plan.md) asks how the bounds change if a decoder can combine two histories. This relaxation gives up the guarantee of using one physical state for all observations.

## What the tight case looks like

At −4 °C the largest errors in both channels come from a change between (240,63) and (240,62). The first number is the canonical coverage byte. The second controls frost. At 7,150 seconds both endpoint fields give the same worst error over the two possible targets. Could a third field interpolate between them?

| Channel | Either endpoint | Best of the 145 other fields |
| --- | --- | --- |
| Normal chord | 0.000524433487 | 0.001047247135 |
| Roughness | 0.002150927563 | 0.004301573560 |

This additional check followed the main comparison. Run `python shading-floor/bisect_witness.py` to rebuild the local candidates without reading the certified transition list. Both raw bytes decrease or stay constant with increasing initial heat. If the two endpoint pairs of a heat interval are identical, there is no intermediate value to find. If their component sums differ by one, only the endpoints are possible. Otherwise the check bisects, stopping with an error if it cannot separate the changes. It reuses the two registered material evaluators. This independently checks local support, while the full sweep establishes which transitions maximize error.
