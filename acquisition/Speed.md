# Does faster acquisition help after quantization?

## Follow-up after the continuous-frost timing result

Reuse the [constructed histories and complete measurement design](Plan.md). Change only the measurement offsets and the frost representation. No new storm groups, fitting, screening or claims about field acquisition. The earlier continuous result motivates this check.

Compare continuous frost with rounding 255 times frost to the nearest integer (ties to even), then dividing by 255 at every read, including the target. Scale the four measurement offsets by 1, 1/2, 1/4 and 1/8. Use the corresponding simultaneous four-minus-one signed image drift as the reference for each material and representation. Keep the target time and physical states fixed. Neither branch changes the stored state.

For both materials and each speed, report RMS error for the forward sweep used at both schedules and for the signed average of forward and reverse used at both schedules. Also test a two-speed estimate (4 times the average at half the offsets minus the original average, divided by 3) whenever both speeds are available. Report whether this improves, ties or worsens the narrower average, using an absolute tolerance of 1e−10 for differences between RMS errors. Keep every outcome.

Count the number of changed frost bytes among the 16 noncentral reads (two histories, two discrete schedules and four distinct offsets) compared with the target. Count each physical read once irrespective of site or lamp. Independently solve for the nearest half-byte crossing on each side of the target under continuous rime decay, restricted to the ±105 second window. Verify every byte against a scalar calculation. Check the average and extrapolation weights on degree three polynomials and require agreement within 1e−10. Check zero offsets and the two material functions independently. Withhold interpretation on failure.

This is a timing and representation diagnostic. An extrapolated image contrast need not correspond to any physically possible state. No guarantee is assumed at discontinuities, melt or real exposure boundaries.
