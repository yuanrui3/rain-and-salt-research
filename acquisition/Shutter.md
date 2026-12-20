# Can a finite exposure reduce the apparent error from frost rounding?

The [earlier point samples](Threshold.md) established that the nearest frost byte transition is 47.93 seconds from the target. A [calibrated rate bound](../observability/Exposure.md) for a continuous signal does not apply at such jumps. This follow-up uses the known transition times to ask how integrating rendered light over time changes the measurement. Publish this design and the synthetic integration checks before computing any new ice results.

## One controlled comparison

Reuse the [constructed weather pair](Plan.md), histories AB and BA, one and four discrete updates through C, the 16 registered sites, phase zero, the same four lights and both fixed materials. Continue C from each saved endpoint with the exact continuous solution. Keep lights simultaneous throughout. Querying the state cannot alter it. No new weather, training, held-out cases, sensor data or lighting choices.

Target time is 120 seconds from the saved endpoint. For each material separately define the target G as the instantaneous continuous-frost response AB minus BA under four updates, minus the same response under one update. Keep all 64 site and light entries. The value of G is specific to this material and these schedules. This is a test of whether the instrument recovers the signed schedule effect, even if the solver itself is inaccurate.

At every observation time encode frost by rounding 255 times the continuous value to the nearest integer, with half ties to even, and dividing by 255. Shade each state before integrating **linear intensity**. At half-width h average uniformly from 120 − h to 120 + h seconds. Use the same h in both histories, schedules and all lamps. The h = 0 case is the instantaneous byte result B. Denote the measured signed response difference by M(h).

**Primary.** At h = 60 seconds compare RMS(M(h) − G) with RMS(B − G). Call the error lower or higher only for a difference exceeding 10⁻¹⁰ in magnitude. Keep ties. Claim a common improvement on this constructed pair only if the error falls for both materials. Also report RMS(M(h) − B), including zero, so disagreement with the instantaneous byte target remains visible. This is an illustrative two-minute integration during a slow change. No typical camera duration or beneficial shutter setting is assumed.

**Diagnostic.** Give the same errors at h = 0, 15, 30, 45, 90 and 120 seconds. For each material find the minimum and maximum of RMS(M(h) − G) on the entire closed interval from 0 to 120 seconds. Give a witness for each and list all transition distances with their history and schedule. These extrema describe sensitivity only. Do not replace the primary width, rank the materials for realism or claim independent replication from the sites.

## Integration and checks

Rime decays exponentially between observations. Solve for every half-code crossing on either side of the target by logarithms. Check that neither the centre nor either outer endpoint is a crossing and that the ice remains thicker than 1.6 mm. Between successive positive crossing distances from the centre, the two endpoint intensities are constant. Hence the integral is affine in h and its average has the form U + V/h. The first interval is constant. The average is continuous at positive crossings because a single instant has zero duration. On each interval check both ends and the squared error's stationary point in reciprocal width if interior. A constant interval needs only one witness.

* Test the [integration and extremum code](shutter.py) on invented step fields with an asymmetric jump, a repeated jump distance, a flat response, an interior optimum and boundary optima. Run `python -B acquisition/test_shutter.py` before any weather replay.
* Verify all physical readouts against the [scalar calculation](verify.py) and recover the archived simultaneous continuous drift magnitudes to 10⁻¹⁰. Reconstruct crossing times independently by bisection to 10⁻⁷ seconds. Check all constant-interval codes using interior samples. No time of zero duration enters an integrated weight.
* Independently clip each constant segment to each shutter window. Compute the alternate material by scalar components and restore original light order. Compare all 64 signed entries for both materials at every reporting width, transition, interval midpoint and extremum witness to 10⁻¹⁰ absolute. Check the extrema by independent scalar minimization on each interval within 10⁻¹⁰ RMS. Stop on disagreement. Retain negative or unresolved results.

These are synthetic readouts of one prescribed history pair. A centred exposure includes later states. It cannot be used as a causal prediction at the centre. A lower error could arise from cancellation between blur and quantization without improving the state or the material.
