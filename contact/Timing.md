# Can timing alone imitate a tilt?

## Design fixed before checking the examples

Use the [four opposed lights](Paired.md) in the same index order. All observations are invented. No changes to existing comparisons, calibration settings, holdouts or archived results. A single camera observes the same flat site. For every light the response at time t is 32 + t. There is no noise, occlusion or motion. A changing common multiplier can produce this response even at a constant normal.

Assign the four lights in every possible order to times −7, −5, −3, −1. Pretend the readings are simultaneous. Count rejection, feasible flat and feasible nonflat assignments in the full slope box. Check all cases both with the existing solver and independently by opposing sums and differences. Keep the first lexicographic feasible example. This tests what a consistency check can miss.

## Two sweeps

Fix the first order to 0,1,2,3. Assign every permutation to times 1,3,5,7 for a second sweep. For each light compare the simple average to straight-line interpolation at zero using actual exposure centres. Count exact recovery of all four intensities and any apparent tilt or rejection under the same test. The target is a simultaneous reading at zero. Verify interpolation using unrestricted independent affine trends under each light. Check missing or unbracketed times, invalid widths and malformed inputs.

For a second check assume that each light's response has absolute second derivative at most one over the complete capture. Treat a finite exposure as a uniform average centred on its timestamp. Evaluate zero duration and duration two ticks. Derive a worst-case per-light interpolation error accounting for exposure averaging. Independently verify attainability by direct integration of both signs of the limiting quadratic, and by exact moment tests. Enumerate all 24 second orders and report the minimum and maximum across orders of the largest per-light error bound, including ties and the repeated and reversed orders. Test whether one order can improve the maximum at a cost to the sum. Check invariance to clock origin and dimensional scaling. Use exact rational arithmetic.

A mismatch blocks interpretation. The bound concerns one interpolated measurement under a smoothness assumption. It is neither an estimate of real drift nor a guarantee for camera auto-exposure, clipping, sudden jumps or a nonlinear material fit. Estimating the smoothness limit requires independent calibration. Neither sweep of a withheld light may enter fitting or filter the evaluation sites.
