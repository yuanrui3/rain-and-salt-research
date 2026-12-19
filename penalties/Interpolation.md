# Rounding preserves the input mean but changes the material mean

For an input i+f with integer i and fractional part f, the output averaged over a uniform offset is (1−f)M(i) + f M(i+1). This line need not pass through M(i+f). Sharing the offset changes the variance of a signed contrast but leaves the individual means unchanged.

[Fixed check](Nonlinear.md) · [Code](nonlinear.py) · [All values](nonlinear.txt)

On the [invented grid](Shared.md), 6,198 of 6,561 records exceeded the numerical tolerance of 10⁻¹² in the RMS difference between mean and continuous responses for each channel and material. The differences were small relative to variation across offsets.

| Material | Channel | RMS mean difference | Shared RMS spread | Independent RMS spread |
|---|---|---:|---:|---:|
| Analytic | Roughness | 3.628e−7 | 9.028e−4 | 1.211e−3 |
| Analytic | Normal | 1.166e−7 | 1.387e−4 | 1.861e−4 |
| Neural | Roughness | 3.660e−7 | 9.031e−4 | 1.212e−3 |
| Neural | Normal | 1.156e−7 | 1.370e−4 | 1.838e−4 |

The shared spread was lower on 4,840 records, tied on 777 and higher on 944 in each comparison. The spread is measured around the mean contrast. Normal differences use vector lengths. The mean normal is left unnormalized.

Run `python penalties/nonlinear.py`. For fractional parts f and g the shared upward jumps overlap over width min(f,g). Their covariance is min(f,g)−fg. Weighting each pair of output increments by this covariance and their contrast signs recovers the shared variance. The diagonal alone gives independent variance. Enumeration checks both calculations as specified. These numbers cover one training phase and a two-code range. They cannot quantify natural variation, perceptual error or performance on storms.
