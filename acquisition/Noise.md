# The noise cost of detecting misplaced detail

The [row swap](Footprint.md) disappeared under both square box averages. Adding the two rectangular averages gave full rank. How much error can still reach the recovered scalar image? We used the [fixed comparison](Inverse.md) with one reading of each of four boxes at **every** site. We assume known alignment, cyclic boundaries and measurement errors in the same units. The reconstruction target is a signed difference in intensity at one light.

| Square side | Local worst gain | Least squares worst gain | Local site SD gain | Least squares site SD gain |
|---:|---:|---:|---:|---:|
| 6 | 13 | 9 | 13 | 3.195736 |
| 7 | 13 | 8.266404 | 13 | 3.316906 |
| 12 | 13 | 9 | 13 | 3.282360 |
| 13 | 13 | 8.841676 | 13 | 3.281424 |

Worst gain is the maximum ratio of output error norm to the Euclidean norm of all four stacked input errors. Site SD gain is the standard deviation at **one** reconstructed site divided by the standard deviation of **one** reading, assuming independent equal-variance errors. On the 12 × 12 tile, unregularized least squares still amplifies independent noise by a factor of 3.28. The worst case is a different question and permits coherent errors across space and scales.

## Two inverses

Let M23 mean a 2 × 3 average looking forward from its origin. In one dimension, subtracting the sum of the first two values from the sum of the first three returns the third value. Applying this along both axes returns the site two places ahead in each direction.

    x[i+2,j+2] = 9 M33 − 6 M23 − 6 M32 + 4 M22

Each output uses a disjoint set of four readings. Each row of the inverse has Euclidean norm √(81+36+36+16) = 13. Orthogonality of the rows gives worst gain 13, and independence gives site SD gain 13.

For least squares, take the unitary Fourier transform along each spatial axis. At a frequency pair, stack the four box responses into h and the measured coefficients into y. The estimate is h* y divided by h* h, with * denoting conjugate transpose. Each forward box response is a product of two one-dimensional averages of exp(i k ω) for k starting at zero. Keeping the phase places the estimate at its original site.

Write c = cos(ω). The sum of squared magnitudes of the length-two and length-three responses is

    S(c) = (1+c)/2 + (1+2c)²/9.

The four-box squared norm h* h factors into S for the row frequency times S for the column frequency. The derivative of S on [−1,1] is at least 1/18. Thus 1/9 ≤ S ≤ 2. The forward singular values lie between 1/9 and 2 on any periodic rectangle with both dimensions at least three. The least squares worst gain is at most 9, attained at the alternating mode when both sides are even.

For independent equal-variance errors, translation symmetry makes the output variance uniform. Its ratio to input variance is the mean of 1/(h* h) over frequencies, by taking the trace of the inverse times its adjoint and dividing by the number of sites. Taking the square root gives the site SD gain. On a square it simplifies to the mean of 1/S over one axis.

## Verification and limits

Run `python acquisition/inverse.py` for the [numbers](inverse.txt). For each declared side we enumerated dense box matrices and checked the full singular spectrum. Every unit reading perturbation gave the expected inverse column, using an independently formed stencil and a dense singular value decomposition for the two references. Each inverse composed with the forward matrix gave the identity. Constants, a boundary impulse and highest-frequency cosines along the two axes and diagonal recovered within 1e−10. Every predicted gain agreed within the same absolute tolerance.

These four planes require distinct information. Computing extra blurred planes from an already blurred image cannot restore its missing modes. Resampling the same noisy frame also produces correlated errors, so the independent-noise column would not apply. These results quantify a property of scalar averaging. They establish neither material identifiability nor the accuracy of a real acquisition.
