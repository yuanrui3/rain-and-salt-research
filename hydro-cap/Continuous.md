# Even every sliding rainfall total can miss the decision

Two probability laws on continuous, piecewise linear rain trajectories give **the same distribution of rainfall depth on every single time interval**, with arbitrary real start and end times. They require opposite decisions in the same synthetic land model. A single time-weighted measurement distinguishes them.

This is equality of the marginal distribution for each interval, **not** equality of the joint distribution across intervals. Retaining member identities across time preserves information lost on reducing the ensemble to a collection of separate distributions. The [design](ContinuousPlan.md) follows an earlier [example](Knots.md) where fractional windows could detect the difference.

## A separation argument for all intervals

Use the same two laws in the [four-bit table](Window.md). A 1 at position j activates a triangular rain pulse with peak 9 mm/h at hour tⱼ and zero rate one hour to either side. The centers are (1,3,4,6) hours. Add active pulses. On [0,7] the result is continuous with linear interpolation between whole hours. The two middle pulses may overlap, but even their sum never exceeds 9 mm/h.

For any interval I the rainfall depth is the sum of the four bits times their respective pulse areas inside I. Recall that the signed probability difference on a word x is

    (−1)^(x₁+x₄) (x₂−x₃) / 7.

If either outside pulse has zero area in I, changing its bit reverses the difference while preserving the depth. Otherwise I starts strictly before hour 2 and ends strictly after hour 5. It therefore contains **both entire middle pulses**. Each contributes 9 mm when active. Swapping their bits preserves depth and cancels the difference. Words with equal middle bits already have zero difference. This exhausts every interval, including those with endpoints inside ramps.

Any statistic based solely on these separate forecast distributions must agree for the two issues. This includes the score of each individual accumulation distribution paired with a common reference. It does not require that any actual rainfall observation have occurred.

## A choice with a strict margin

Use the [hourly land update](Plan.md) on the exact integrals over seven complete hours, starting at X = C−9 mm. This is below rC. With one active bit at hour t, 4.5 mm arrives in each of bins t and t+1. Neither the intake nor storage cap discards any input. The last pre-recharge excess is

    W(t) = r⁶X + 4.5(r^(7−t) + r^(6−t)).

This increases strictly with t. Set the terminal requirement to r times the midpoint of W(3) and W(4). With two or more active bits, runoff is at least 18−9−6(1−r)C > 1 mm, since each of the first six recharges creates at most (1−r)C mm of room. The one-millimetre runoff limit thus excludes them all. The dry case fails the moisture requirement. Again only 0010 and 0001 succeed.

For a shutter at minute 420 and return at 450 before sunset at 480, both issues offer the same trip. The probabilities of meeting these two conditions are 3/7 and 4/7. With +1 for success, −1 for failure and zero for home, the better choices are home under A and a trip under B. The time horizon, initial condition, peak and cutoffs were constructed. There is no measurement of actual vegetation, travel, calibration or player benefit.

## What distinguishes the laws?

Consider the integral of time times rate divided by 9 mm. This is an unnormalized first moment with units of hours, using one pulse's volume as a fixed divisor. By symmetry it equals x₁ + 3x₂ + 4x₃ + 6x₄ in hours. The probability it exceeds 10 hours is zero under A and 1/7 under B. This diagnostic needs ordered information. It does not imply that a first moment suffices on other supports.

[Checks](check_continuous.py) verify the pulse geometry, cancellations on the signed support, runoff bound, two decisions and weighted event. The full continuum of intervals is covered by the two cases above rather than a sampling grid.
