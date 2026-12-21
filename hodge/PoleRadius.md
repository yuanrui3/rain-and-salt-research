# How much uncertainty remains in one arc of possible normals?

The [identical-stream example](PoleWitness.md) rules out a perfect choice between keeping the raw display and correcting its flagged endpoint. What if the decoder can give a third answer? Here we give it **extra information**. The unknown action normal lies on a known circular arc. This calculation is separate from the recording protocol and supplies no new decoder to that comparison.

Let n(t) = (−sin t, 0, cos t) and k = n(0). The action response at one site is n(t) − k. Consider just 0 < t ≤ b with 0 < b < π/2. In the ideal two-site construction every t in this interval produces the same pair of histories and flags. The zero case itself would have a different flag. Continuity still lets us use the limit as t tends to zero when bounding the **supremum** error.

![Geometry of the response uncertainty and the errors of four estimates](pole_radius.svg)

## Four answers to the same bytes

Measure Euclidean error in the signed response at the uncertain site. All other sites in the constructed family have known response zero.

| Allowed answer | Estimate | Worst error on this arc |
|---|---|---|
| Raw | 0 | 2 sin(b/2) |
| Restore flagged endpoint | n(b) − k | 2 sin(b/2) |
| Any response vector | (n(b) − k)/2 | sin(b/2) |
| Keep k and require a unit second endpoint | n(b/2) − k | 2 sin(b/4) |

The third and fourth rows are optimal in their respective classes. For full-field RMS divide by √221. This assumes the other responses are returned exactly.

**Unconstrained vector.** The two extreme responses are separated by 2 sin(b/2). Any estimate must lie at least half this distance from one extreme, counting the limit at zero. Set c = cos(b/2). Adding k to the proposed midpoint gives c n(b/2). Its squared distance to n(t) is 1 + c² − 2c cos(t − b/2), at most 1 − c². This attains the lower bound. Its proposed second endpoint has length c < 1.

**Unit second endpoint.** For any unit answer u, the smaller of u·k and u·n(b) cannot exceed their average, c u·n(b/2), which is at most c. Thus at least one extreme has chord error at least √(2 − 2c) = 2 sin(b/4). The midpoint of the shorter arc attains that error since every t is within b/2 radians of it. This proof also covers guesses out of the arc plane.

## Limits of the conclusion

The real example uses b = 3/128 radians. A larger diagram angle illustrates the geometry. The supplied arc need not exhaust the possible originals of these bytes. The lower bounds also apply to a larger compatible family containing it, but the matching upper bounds depend on knowing the restricted family. The formulae concern ideal arithmetic. Finite input precision can preclude arbitrarily small positive angles. No frequency model or perceptual threshold is assumed.

Run `python hodge/test_pole_radius.py` to check the distances, the known arc endpoints, off-plane candidates and the illustration. The [byte tests](test_pole_mask.py) separately check finitely many actual inputs.
