# A sweep can pass every sampled difference and still turn too slowly

The [flat reflection model](Plan.md) has nonnegative derivatives in x = 1 − cos φ. The [sampled test](Results.md) checks divided differences at seven positions. Here is an additional necessary condition that uses the same readings and the behavior **between** them.

Use relative azimuths 0°, 30°, …, 180°. At the corresponding seven x values set

    y(x) = (1/4 + x(x−1/8))/8.

These are invented readings. The smallest nonzero x is 1−√3/2, greater than 1/8. All sampled first differences are positive. Second divided differences equal 1/8. Higher ones vanish. The same seven values therefore pass all 120 inequalities simultaneously without adjustment.

Yet no smooth response with nonnegative first and fourth derivatives can match the readings to within 2% of each value. This conclusion applies to any interpolant in that class, even if the formula for y is discarded after sampling.

## Checking the derivative at zero

Let P be the cubic interpolating a candidate response f at 0 and three positive nodes a < b < c. Then

    P′(0) ≥ f′(0) ≥ 0.

To see this, subtract P and a multiple K of x(x−a)(x−b)(x−c) from f. Choose K so the remainder has zero derivative at zero. The remainder has a double zero at zero and three more zeros, so repeated applications of Rolle's theorem give 24K = f⁽⁴⁾(ξ) ≥ 0. Thus P′(0)−f′(0) = Kabc ≥ 0. It suffices for f to have four continuous derivatives.

Compute P′(0) as a weighted sum of the four readings by differentiating the cubic cardinal polynomials. The weights w have signs −,+,−,+. With uncorrected y the sum is −1/64 for every choice of a,b,c. If each reading moves by at most a fraction t of its original value, the sum increases by at most t times the sum of |w|y. At nodes 0, 1/2, 1 and 2 the weights are −7/2, 16/3, −2 and 1/6. These four alone require t ≥ 1/49.

## A sharp tolerance for the derivative class

The strongest of the 20 checks uses 0°, 30°, 90° and 180°. Its lower bound is

    t = (15 + 32√3)/2847 ≈ 0.0247368.

Multiply these four original readings, in order, by 1−t, 1+t, 1−t and 1+t. Their interpolating cubic has zero linear term and strictly positive constant, quadratic and cubic coefficients. It meets the same fractional tolerance at all three other nodes. Thus it has nonnegative derivatives of every positive order on [0,2] and attains the lower bound. This proves sharpness for the derivative restrictions. It does not construct a GGX material.

The choice of four nodes matters. Replacing 180° by 150° gives the weaker bound 1/41. The cubic from those four limiting corrections misses the 180° reading by 3/82, exceeding its own tolerance.

## Strictly positive sampled differences

As a follow-up, add x⁶/65536 to each reading. All 120 sampled divided differences are now strictly positive. The same four angles still certify a sharp tolerance between 2.468% and 2.469% for the derivative class.

The [test](test_origin.py) uses rational arithmetic with √3. For the first example it independently solves the 20 interpolation systems at 90 decimal digits and checks agreement to 75 decimal places. No measured sweep was rescored. A tilted surface, changing footprint or a different reflection law may fall outside the assumptions.
