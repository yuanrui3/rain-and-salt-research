# How much brightness change can measured relief explain?

## Design fixed before the synthetic check

Use only invented records. No survey data, image scoring, fitting, holdout selection or changes to the contact and material comparisons. This diagnostic addresses a possible confound when evaluating signed changes across a time skip.

At each visit use four height readings in west, east, south, north order at distance h from the registered site along orthogonal axes. All lengths use one unit. Each height ranges independently within its closed interval. Permit an arbitrary vertical translation and a residual additive planar tilt with two independent bounded slope components per visit. Locations are exact. Use central secants p and q along x and y, including the possible tilt. The geometric normal is the unit vector along (−p,−q,1). This defines the scale of the measurement. It does not recover finer relief.

For one fixed, known, nonzero distant light vector, normalize it and compute the positive part of its dot product with this normal. Use unit diffuse gain, no ambient light, cast shadows or interreflection. Report the exact attainable interval under this model. For two independently uncertain visits report the signed interval for later minus earlier. Flag a sign only if zero is excluded. Missing heights must withhold a result. Per-light intervals need not be jointly attainable. Never use these bounds to choose or drop lights.

## Validation

Use rational inputs and compare extrema before rounding. Check rectangle corners, edge stationary points and interior stationary points. Independently verify both global bounds using a second method that does not reuse the stationary candidates. Include all ordered closed subintervals with endpoints in {−2,−1,0,1,2} on both axes and all nonzero light triples in {−1,0,1}³. Include degenerate rectangles, grazing, backlighting, and singleton ties. Count cases where the four corners miss a clamped extremum. Counts apply to this grid only.

Check transfer from heights using endpoint enumeration, invariance to a common height shift, scaling of lengths and lights, axis exchange, and widening of tilt bounds. Test malformed inputs. Include two examples with h = 1, east height 1 and other heights zero after a flat initial visit, light (1,0,1). First allow no tilt. Then permit an independent x tilt of ±1/4 on each visit. Verify reversal of visit order and distinguish strict sign from equality. Test a relief feature between samples that escapes this stencil. Any disagreement blocks interpretation.

Measured response outside the allowed interval would challenge the combined assumptions. It would not single out material change or establish a neural advantage.
