# Which changes in time affect the preferred weight?

On the [duration grid](SweepTransfer.md), smooth changes and byte jumps led to different timing errors. With continuous frost, the even temporal component contributed more than the odd component to the quadratic coefficient in all 13 cases, including the calibration pair. With byte frost it dominated eight times. The odd component dominated four times, and one case tied at zero. Both materials gave the same counts.

The mean also matters. A [calibration test](SweepBracket.md) considers what can be inferred without a central measurement. For the neural byte case at k = 8, the two pure terms in the linear coefficient sum to about +3.41 × 10⁻⁹. The mean–even interaction adds −7.03 × 10⁻⁹, reversing its sign. Ignoring that interaction would reverse the predicted direction of the initial change in noiseless error as the weight increases.

## Four slots suffice for an exact decomposition

Use the [joint weights](SweepJoint.md). Let Aλ² + Bλ + C be the mean squared signed error before adding noise. At each site and lamp subtract the target intensity from the readings at the four ordered slots. Resolve each branch into four mutually orthogonal vectors, dividing each dot product by the squared length of the corresponding vector.

| Component | Vector |
|---|---|
| Mean | (1, 1, 1, 1) |
| Linear | (−3, −1, 1, 3) |
| Even | (1, −1, −1, 1) |
| Odd | (−1, 3, −3, 1) |

Call the four branch coefficients for these components m, l, e and o. Let s = (−1, 1, 1, −1) be the contrast signs. Write rᵢ for the change from equal weighting to the three-read correction in branch i if that branch had lost the specified sweep. Each correction has zero sum and first moment. Thus r depends only on e and o. If branch b lost the sweep, the signed error is

    s·m + sᵦ rᵦ − λ sᵦ Σ(i≠b) rᵢ.

For a given lamp, 36 of 78 designs put it at both inner and outer times. Indeed, six reverse pairs use its outer times and six use its inner times. Picking one of each gives 36. The other designs put it at just two opposite times, where every sampled signal is affine and r vanishes.

For a mixed design, deleting an outer slot gives even response −5/6 and odd response of magnitude 5/6. Deleting an inner slot gives even response 5/14 and odd magnitude 15/14. Time reversal flips only the odd response, so the mixed even–odd terms vanish in the average over loss positions. The mean even response is (36/78)(−5/6 + 5/14)/2 = −10/91. It does not vanish.

## Computing the two coefficients

For v equal to e or o, set H = 3[(5/6)² + q²]/13, using q = 5/14 or 15/14 respectively. Average the squared error over all four missing branches, all four lost positions and all 78 designs. Expanding the expression above gives these contributions per site and lamp.

    A(v) = H [2(Σ vᵢ)² + Σ vᵢ²] / 4
    B(v) = H [Σ vᵢ² − (Σ vᵢ)²] / 2
    B(mean, even) = −5 (s·m)(s·e) / 91

Sum the two contributions to A and the three to B, then average across sites and lamps. For a single nonzero branch with unit mean and even coefficients the pure B terms vanish but the interaction equals −5/91.

## All components

Columns give k, even and odd contributions to A, even and odd contributions to B, then the mean–even interaction in B. Magnitudes below 10⁻²⁴ display as zero. Dominance counts use unrounded values with absolute tolerance 10⁻¹⁸.

```
reference continuous
2 8.92130929e-15 3.2542795e-19 -4.6605419e-15 -1.62205065e-19 -5.62608468e-17
3 5.58215118e-14 2.21991184e-18 -2.69288021e-14 -1.05124738e-18 -4.45548606e-16
4 2.51237889e-13 9.60583e-18 -1.18061145e-13 -4.51008822e-18 -1.98834815e-15
5 8.50856739e-13 2.967685e-17 -4.00633703e-13 -1.41579445e-17 -5.96491455e-15
6 2.31041474e-12 7.15086278e-17 -1.11025147e-12 -3.52903617e-17 -1.32425475e-14
7 5.30526976e-12 1.43456771e-16 -2.63949022e-12 -7.43026899e-17 -2.29896807e-14
8 1.07449843e-11 2.51688433e-16 -5.59893447e-12 -1.38165055e-16 -3.21055233e-14
9 1.98376244e-11 4.00505387e-16 -1.09074159e-11 -2.3354273e-16 -3.63567227e-14
10 3.42193777e-11 5.91949065e-16 -1.98831623e-11 -3.64006795e-16 -3.31744177e-14
11 5.60453881e-11 8.20316184e-16 -3.42295544e-11 -5.24029371e-16 -2.43607505e-14
12 8.77563015e-11 1.05992451e-15 -5.57275959e-11 -6.91343171e-16 -1.56191866e-14
13 1.31114044e-10 1.25497775e-15 -8.54486787e-11 -8.24694324e-16 -1.14416733e-14
14 1.85336785e-10 1.33392269e-15 -1.22519235e-10 -8.77954577e-16 -9.75281487e-15
even-odd-tie 13 0 0
reference byte
2 1.02215785e-11 9.16417384e-13 0 0 -3.94764412e-12
3 0 1.8425434e-11 0 0 0
4 1.09295509e-10 1.95771572e-11 5.45325456e-11 -4.88912478e-12 -3.16802566e-11
5 0 0 0 0 0
6 2.36670352e-09 3.07600171e-10 -5.9533406e-10 -1.48787736e-10 -5.82806573e-11
7 2.455002e-09 2.62762751e-10 -4.60165874e-10 4.25297499e-10 -2.54432582e-09
8 2.08313024e-09 1.27865998e-09 4.14141907e-09 -7.20596937e-10 -7.06012869e-09
9 1.46390834e-08 1.31246954e-09 -5.80848164e-09 -5.20760423e-10 -4.55257887e-11
10 6.81755117e-10 5.7281201e-09 1.22796379e-09 -8.60819887e-10 -9.0432693e-09
11 2.01187145e-09 2.61178111e-09 2.25005417e-10 4.59319563e-09 1.25615924e-09
12 3.00148707e-08 2.2878562e-09 -1.15022275e-08 4.17275728e-09 1.24515663e-09
13 1.76802888e-08 1.22902859e-08 -6.41300122e-10 -1.17939942e-09 3.67531506e-09
14 2.18522739e-08 2.32084489e-08 2.60955078e-08 -1.51334077e-08 2.67894643e-08
even-odd-tie 8 4 1
neural continuous
2 8.84526122e-15 3.23640969e-19 -4.61738387e-15 -1.61286443e-19 -5.59781492e-17
3 5.54822514e-14 2.21015236e-18 -2.6753786e-14 -1.04644052e-18 -4.43750749e-16
4 2.50035422e-13 9.57477787e-18 -1.17460852e-13 -4.49452436e-18 -1.98277415e-15
5 8.47659542e-13 2.9616462e-17 -3.99019947e-13 -1.41251927e-17 -5.95636051e-15
6 2.30387417e-12 7.14459753e-17 -1.10679436e-12 -3.52472573e-17 -1.3242659e-14
7 5.29473027e-12 1.4348398e-16 -2.63342843e-12 -7.42869811e-17 -2.30240809e-14
8 1.07317899e-11 2.51973901e-16 -5.59020223e-12 -1.382638e-16 -3.22024848e-14
9 1.98266644e-11 4.01289123e-16 -1.08977971e-11 -2.33911923e-16 -3.65220735e-14
10 3.42213144e-11 5.93539074e-16 -1.98784924e-11 -3.64887115e-16 -3.33704188e-14
11 5.60806757e-11 8.23077353e-16 -3.42435291e-11 -5.25728172e-16 -2.45165779e-14
12 8.78615369e-11 1.06417797e-15 -5.57867262e-11 -6.94120654e-16 -1.56828769e-14
13 1.31347345e-10 1.26066928e-15 -8.55950966e-11 -8.28496506e-16 -1.14326462e-14
14 1.85771223e-10 1.34005816e-15 -1.22803952e-10 -8.82054681e-16 -9.74093066e-15
even-odd-tie 13 0 0
neural byte
2 9.93795998e-12 8.90989515e-13 0 0 -3.83810868e-12
3 0 1.82161052e-11 0 0 0
4 1.08559526e-10 1.93794303e-11 5.37978293e-11 -4.82325366e-12 -3.15378912e-11
5 0 0 0 0 0
6 2.35686054e-09 3.06024591e-10 -5.93972853e-10 -1.47972591e-10 -5.78898839e-11
7 2.44481767e-09 2.61773482e-10 -4.57350789e-10 4.23637429e-10 -2.53367025e-09
8 2.07671253e-09 1.27411005e-09 4.12850802e-09 -7.17779935e-10 -7.03446163e-09
9 1.46068797e-08 1.30958232e-09 -5.79556244e-09 -5.1960215e-10 -4.55622151e-11
10 6.78857373e-10 5.72174214e-09 1.22242402e-09 -8.62372871e-10 -9.01456814e-09
11 2.00471043e-09 2.60852175e-09 2.24944283e-10 4.58743001e-09 1.25666761e-09
12 2.9992783e-08 2.28567201e-09 -1.1491632e-08 4.1679428e-09 1.24763946e-09
13 1.76862406e-08 1.2287797e-08 -6.41883075e-10 -1.18493262e-09 3.67225979e-09
14 2.18479244e-08 2.32061081e-08 2.61109182e-08 -1.51326129e-08 2.68097661e-08
even-odd-tie 8 4 1
```

Run `python -B acquisition/test_sweep_curvature.py` for the [planned checks](SweepCurvaturePlan.md). The calculation builds two 16 × 16 matrices from the intercept and slope of each signed measurement operator. The tests compare them with the formulas above and with direct scoring of all loss positions. These coefficients describe a fixed synthetic design. No camera spectrum was measured.
