# The ranking changes once as exposure rises

At 15°, the higher penalty had lower contrast error below a gain of about **24.323918** and higher error above it. This ordering held up to gain 64, including the entire interval from 60 to 64. The [earlier six gains](ClipTransfer.md) had placed the switch somewhere between 16 and 64.

We found one crossing, no tangencies, no zeros at breakpoints or endpoints and no interval of equality. The crossing lies strictly between 24.323918047 and 24.323918048. The digits specify a reproducible numerical bracket for these computed inputs. They do not give the precision of a physical exposure calibration.

## Why the sweep is finite

Write b = 1/g for the ceiling in original signal units. For each history, cap the predicted and target signal at b. Subtract the two capped targets from their respective capped predictions, then take the difference between histories. The resulting contrast error is affine in b until another input reaches the ceiling.

The difference in sums of squared contrast errors is therefore quadratic on each interval. We subtract the lower penalty’s sum from the higher one. Its sign ranks the two RMS errors because the denominator is the same 41,984 cells. The original six comparisons also retained their signs under the 10⁻¹⁰ RMS tie rule. The continuous search uses exact equality.

We found 12,603 distinct interior thresholds in the computed signals, including thresholds whose contributions cancel. The [sweep](clip_segments.py) converts each binary64 input to an integer in a common power-of-two unit. It changes only the coefficients for affected cells and checks continuity at every event. Several readings at the same threshold change together.

The [root check](clip_roots.py) splits at any interior vertex and brackets a zero on each strictly monotone piece with opposite endpoint signs. A separate quadratic-formula count compares the radical to each boundary by exact squaring with sign checks. The [analysis](clip_crossing.py) checks direct clipped sums at both limits, at three intermediate ceilings and between crossings. A [second check](test_clip_crossing.py) tests the decimal bracket by direct summation and includes invented repeated roots, coincident endpoints, a zero interval and a crossing exactly at a threshold.

[Plan](ClipCrossingPlan.md). Run `python -B penalties/test_clip_crossing.py`. The program prints the computed threshold count and rational root bracket. The exact arithmetic starts after the lighting calculation. A change in floating-point evaluation can split nearly equal thresholds. This retrospective ranking concerns a single ring and the original 164 synthetic pairs. It does not bound errors in the shader, account for sensor noise or establish generalization.

[Deleting one weather pair](ClipDelete.md) tests whether a single pair accounts for the reversal at gains 60 through 64.
