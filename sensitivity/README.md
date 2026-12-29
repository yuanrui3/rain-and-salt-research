# A full-rank lighting setup can still give a weak measurement

**In seven of twelve full-rank cases, a change in shape produced less than one noise unit of signal in the weakest direction.** This experiment uses invented lighting and noise. The threshold is a diagnostic choice. It has no measured relationship to human visibility.

[Plan fixed before scoring](Plan.md) · [Local model](design.py) · [All 30 cases](results.txt) · [Independent calculation](audit.py)

## What the camera can distinguish

The [earlier screen](../drying/README.md) asks whether width and two tilt directions change the readings independently of two brightness terms. We now ask how large that change is. One contrast unit corresponds to a change of 0.1 in log exponent or 0.01 in either tilt coordinate, or a combination of unit length after scaling. The exponent controls a synthetic highlight. It has no calibrated conversion to engine roughness.

For each light, divide the difference between two independent readings by its assumed noise standard deviation, √2 times the single-reading value. Remove the two brightness columns by projecting the three scaled shape derivatives away from their span. The smallest singular value gives the shortest resulting signal over all unit contrasts. A value of zero means at least one combination is locally unresolved. Values below one are called weak when all three shape directions remain independent.

| Layout | Single-reading noise | Rows | Projected rank | p = 4 | p = 16 | p = 64 |
|---|---:|---:|---:|---:|---:|---:|
| Full | .001 | 12 | 3 | 1.140 | 6.695 | 8.310 |
| Full | .010 | 12 | 3 | 0.114 | 0.669 | 0.831 |
| Noisy | .001 | 12 | 3 | 0.839 | 1.248 | 1.688 |
| Noisy | .010 | 12 | 3 | 0.084 | 0.125 | 0.169 |
| Planar | Both | 8 | 2 | 0 | 0 | 0 |
| Masked | Both | 8 | 2 | 0 | 0 | 0 |
| Ring | Both | 12 | 2 | 0 | 0 | 0 |

Full adds four lights outside the original plane. Noisy uses the identical directions but multiplies noise by ten on those four. Masked blocks them before any response is evaluated. Its remaining geometry matches Planar. Ring holds the half angle constant. Ring loses width after compensating for amplitude. Planar and Masked lose transverse tilt. With independent unknown gain at every reading the entire shape signal disappears in every layout.

## What changed the decision?

At p = 16 in the full layout with noise .010, fixed brightness gave a minimum of 1.247. Allowing brightness to change reduced it to 0.669. The same threshold crossing occurred at p = 64. Five more crossings occurred on the ring where amplitude could exactly imitate a width change. All seven went from above to below one. The remaining 23 cases kept the same decision. The cases share layouts and do not constitute independent trials. Only two cases belong to both groups of seven. Five of the seven weak full-rank measurements were already weak with brightness fixed.

An [additive camera offset](Offset.md) shared by both branches cancels. Allowing an arbitrary difference between branches weakened one more full-rank case below the threshold. A smaller offset uncertainty equal to the base reading noise changed no decisions.

We also evaluated the original nonlinear intensity at two endpoints along each of the twelve full-rank weakest directions. We allowed different endpoint brightnesses with a fixed mean. Neither the full displacement nor one hundredth of it changed any decision after dividing the signal by the displacement fraction. Both endpoint amplitudes stayed nonnegative. These probes do not give a global minimum over nonlinear changes.

## Reproduction

Run `python sensitivity/measure.py` and `python sensitivity/audit.py` from the repository root. The first checks the analytic derivatives against finite differences and compares orthogonal projection with direct least squares and a QR complement. The second rebuilds the geometry using half angles, calculates weighted regression residuals and checks the spectrum through a small Gram matrix. The four extra lights remain fixed. No sample data, measured noise, fitting to withheld observations or new weather groups enter these checks.
