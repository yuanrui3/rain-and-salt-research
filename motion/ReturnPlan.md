# Can adjacent views detect a change that happens out of sight?

This proposed control uses the [published sphere](../motion/README.md). That study measured successive views. Here each anchor keeps its own record between sightings. We fix the rules before computing repeat-view results. No model fitting, camera images, held-out groups or visibility claims are involved.

## Matched tracks

Reuse all 216 IDs, the object frame, the 0.6 geometric visibility rule and the attached normal from [the existing calculation](../motion/turn.py). Replay two turns at the original angular increment, including frames 0 through 40. Keep one track per physical ID. Compare three types of observations.

1. For every consecutive pair of sightings with frame gap one, measure the object-space angular change.
2. For consecutive sightings with gap greater than one, measure the change across the gap and report the number of missing views.
3. For each anchor, find its first sighting in frames 0 through 19, then compare it with the sighting exactly one turn later. Check that the visible set at each repeated pose agrees before comparing. Do not treat frame 40 as a second independent return.

For each type report eligible observations, distinct IDs, missing IDs and mean and maximum angular change in degrees. Average observations within each anchor first and then average eligible anchors equally. Separately measure absolute error relative to the attached reference at every visible sample with the same weighting. No eligible observations means unavailable. List departures and arrivals separately from comparisons.

## Fixed controls

* Attached, smooth and sliding keep the previous definitions. Do not reuse the previous camera-space frozen control, which was reset for each pair.
* In a fourth stream, start with the attached object normal for each ID. At each reappearance after a gap, reverse both of its tangent components, retaining the radial component. Carry this orientation through the next visible run. Alternate on each subsequent reappearance. A first sighting has no previous record, even when it occurs after frame zero. Use the geometric mask for every stream.
* Apply the same tracking code to the reverse pose sequence, initializing each stream again. This checks dependence on the start direction. Do not pool forward and reverse results.

The prediction is that the fourth stream can pass every adjacent stability comparison and fail after a gap. Conversely a periodic sliding pattern can return to its original orientation despite drifting during a visible run. Smooth can pass stability checks while having incorrect detail. Require each predicted failure to exceed 10⁻⁹ degrees and each predicted tie to stay within that tolerance. It is a numerical check, not a threshold for visibility. Retain all failures. If an individual tangent perturbation vanishes, include the resulting tie.

## Independent checks

Before scoring, test invented visibility runs with a missing initial view, a single sighting, consecutive gaps, a final departure and no return. Reject duplicate IDs, reordered identities without a matching remap, invalid unit vectors and mismatched pose masks. Verify the repeat angle of the reflected normal independently using twice the arctangent of the tangent magnitude divided by the radial component. Check track membership and summaries independently using the scalar geometry and explicit frame-by-frame enumeration. Require exact count agreement and angles within 10⁻⁹ degrees. Stop interpretation on any disagreement.

A record here is a diagnostic construction. A real reappearance may include a change in the physical material. Comparing that case would require a paired unchanged control and evidence of what happened between sightings.
