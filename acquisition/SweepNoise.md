# Shared noise changes which observations are worth keeping

For the neural material with continuous frost and full offsets, [timing weights](SweepRepair.md) minimize average squared error among the three policies when readings are noiseless. If each reading has its own independent error, averaging all available data takes the lead above a standard deviation of about 0.000269. If the same error affects all four branches of a sweep, dropping the same sweep everywhere takes the lead above about 0.000047. Both thresholds are in dimensionless image-response units. A [joint solution](SweepJoint.md) also changes the intact weights.

The distinction between an average and a maximum matters even without noise. For neural byte frost at full offsets, common deletion reduced the maximum error from 0.00052860 to 0.00052281 relative to keeping all available readings. Yet mean squared error increased from 1.9995 × 10⁻⁷ to 2.0355 × 10⁻⁷. At half offsets with shared noise alone, all three policies have a range where they are best.

## Deriving the noise cost

Use the [same single missing sweep](SweepMissing.md) and average uniformly over 78 designs and 16 loss positions per design. At each site and lamp a reading has an independent branch-and-sweep error of variance p² and an additional error of variance c² common to all branches of that sweep. The components are independent, centered, uncorrelated across sweeps and independent of the loss. Correlation between sites or lamps does not enter the expectation of a mean of squared entries. The simultaneous target is fixed and noiseless.

Expected mean squared error is the noiseless value plus α p² + β c². For each lamp, α sums the squared reading weights across branches. For β, first sum the signed branch weights within each sweep, then square and sum over sweeps. The contrast has two positive and two negative signs.

* **A** uses every available reading. The three intact means contribute 3/4 to α. The affected mean contributes 1/3. Its weight vector differs from a uniform four-read mean by squared distance 1/12, giving β.
* **C** drops the same sweep in all branches. Four three-read means give α = 4/3, and shared errors cancel.
* **R** balances the remaining times. For a surviving triple with sum S and sum of squares Q, the squared weight norm is Q/(3Q − S²). Let H be its average across designs, lamps and deletions. Then α = 3/4 + H and β = H − 1/4.

## Reading the results

The first three lines give α and β. Each condition lists noiseless mean squared errors in A, C, R order. The next lines vary p alone, c alone, then both equally. Each entry gives the component standard deviation, policies minimizing error at that value, and the winner immediately above it. For example, AR/A means a tie between A and R followed by A. The last winner persists to infinity. We compare rational lines using the computed floating-point intercepts before rounding the displayed thresholds.

```
A 13/12 1/12
C 4/3 0
R 827/728 99/728
reference continuous 1.0 3.817172278e-09 3.029164642e-10 2.665398404e-12
private 0=R/R 0.000269151372=AR/A
shared 0=R/R 4.69883691e-05=CR/C
equal 0=R/R 0.00019031876=AR/A
reference continuous 0.5 9.53479812e-10 7.55234084e-11 1.665713208e-13
private 0=R/R 0.000134553565=AR/A
shared 0=R/R 2.35401607e-05=CR/C
equal 0=R/R 9.51437383e-05=AR/A
reference continuous 0.25 2.383191303e-10 1.886799329e-11 1.041045628e-14
private 0=R/R 6.72740175e-05=AR/A
shared 0=R/R 1.17758185e-05=CR/C
equal 0=R/R 4.7569914e-05=AR/A
reference byte 1.0 2.006752028e-07 2.042924579e-07 1.928843455e-07
private 0=R/R 0.000384653797=AR/A
shared 0=R/R 0.000289637632=CR/C
equal 0=R/R 0.000271991309=AR/A
reference byte 0.5 1.670516747e-09 1.883774204e-09 1.596030777e-09
private 0=R/R 3.76109787e-05=AR/A
shared 0=R/R 3.76109787e-05=AR/A 5.05874439e-05=AC/C
equal 0=R/R 2.65949781e-05=AR/A
reference byte 0.25 0 0 0
private 0=ACR/A
shared 0=ACR/C
equal 0=ACR/A
neural continuous 1.0 3.806090524e-09 3.028831063e-10 2.666780113e-12
private 0=R/R 0.000268760075=AR/A
shared 0=R/R 4.69856507e-05=CR/C
equal 0=R/R 0.000190042072=AR/A
neural continuous 0.5 9.507090897e-10 7.551437315e-11 1.666575644e-13
private 0=R/R 0.000134357883=AR/A
shared 0=R/R 2.3538736e-05=CR/C
equal 0=R/R 9.50053699e-05=AR/A
neural continuous 0.25 2.37626432e-10 1.8865691e-11 1.041584473e-14
private 0=R/R 6.7176172e-05=AR/A
shared 0=R/R 1.1775098e-05=CR/C
equal 0=R/R 4.75007267e-05=AR/A
neural byte 1.0 1.999472355e-07 2.035498833e-07 1.921843142e-07
private 0=R/R 0.00038396354=AR/A
shared 0=R/R 0.000289097066=CR/C
equal 0=R/R 0.000271503223=AR/A
neural byte 0.5 1.657669676e-09 1.869287082e-09 1.583756539e-09
private 0=R/R 3.74660764e-05=AR/A
shared 0=R/R 3.74660764e-05=AR/A 5.03925477e-05=AC/C
equal 0=R/R 2.64925167e-05=AR/A
neural byte 0.25 0 0 0
private 0=ACR/A
shared 0=ACR/C
equal 0=ACR/A
```

Run `python -B acquisition/test_sweep_noise.py` for the [planned checks](SweepNoisePlan.md). Unit perturbations check both variance coefficients, direct contrasts check the intercepts and independent linear inequalities check the winning intervals. These results concern expected squared error under a hypothetical noise model on one synthetic history pair. They do not measure hardware noise, predict the probability of winning or estimate expected RMS.
