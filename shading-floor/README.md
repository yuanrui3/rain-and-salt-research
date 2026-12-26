# Can a more accurate save improve the largest shading error?

A pond can miss one extra timestamp when a boundary moves only a tiny amount. Yet the largest normal and roughness errors were identical to twelve decimal places in the [fixed rounding experiment](../finite-save/Results.md). The [new protocol](Plan.md) asks whether a [grid-constrained table](../grid-cover/README.md) can do any better on peak shading magnitude.

## The local question

Suppose a transition changes a registered roughness value from 0.30 to 0.40. Both sides are in one indivisible input cell. The decoder must answer both with the same value.

* Returning 0.30 or 0.40 makes the larger error 0.10.
* If 0.35 is possible, it reduces the larger error to 0.05.
* A midpoint that exists at one site might be incompatible with the other sites. The whole field must be reachable together.

For normals, even the midpoint of two unit vectors need not have unit length. We therefore compare a general half-distance bound with a search through the fields actually reachable at that time. This example is invented. No measurement of shading on the optimized table enters the protocol.

## Why a local calculation can constrain a whole table

For any save code assigned to both sides, its prediction at the changing observation has to serve both targets. Allowing the decoder to choose a different center field for each observation gives it more freedom than restoring a single heat. If even this relaxed problem incurs error at least E for one transition, then every common-heat table on that grid incurs a peak error at least E. Maximizing over transitions collects the strongest of these bounds. A gap between this lower bound and a tested table does not show that any better table exists.

The grid coincidence check is essential. A transition exactly on a storage boundary can have different predictions on its two sides. This analysis requires a verified absence of those coincidences. It also requires the input to the encoder to be real heat before the table lookup.

## A case where the lower bound is loose

Let a single observation move through roughness values 0, 0.25, 0.50 and 0.75 inside one indivisible cell. Any adjacent pair can be covered by one of its endpoints with maximum error 0.25. One center for the whole cell incurs at least 0.50 if it must be a reachable value. Checking each adjacent pair independently discards this joint constraint.

The opposite problem occurs when a change lies exactly on a grid boundary. Two records can then restore the values on opposite sides exactly, even though the two-point bound for one record would be positive. The study therefore verifies that no reference transition falls on a grid boundary.

## Controls

Run `python shading-floor/test_bounds.py`, `python shading-floor/test_floor.py`, `python shading-floor/test_extrema.py` and `python shading-floor/test_audit_floor.py`. The last test cross-checks candidate minima by scalar site distances on invented fields and recovers attainable symbols by reversing simultaneous raw changes together.
