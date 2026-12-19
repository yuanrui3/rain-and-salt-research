# A material can look more stable by dropping the response

The [first grid](Equal.md) checked how a change in state reaches the packed frost signal. This [separate test](Codes.md) starts with packed frost. Both histories now shift by exactly the same number of codes. The difference between their inputs therefore stays fixed, but each **level** can move. We asked which material reproduces the resulting change in a fixed analytic target.

## Results

We evaluated every ordered quadruple of codes in 0–217 with matching contrasts, using the same code across 16 registered sites in each branch. There were 6,906,894 cases, including 94,178 with a common shift of one code in either direction.

For each channel, **drift** is the change in the material contrast between schedules. **Error** subtracts the analytic drift before measuring length. Pooled values are RMS over cases and sites. Normal values measure vector differences in a common tangent frame, not angles.

| Material | Roughness drift | Roughness error | Normal drift | Normal error |
|---|---:|---:|---:|---:|
| Analytic target | 0.009881 | — | 0.003876 | — |
| Base | 0 | 0.009881 | 0 | 0.003876 |
| Internal frost fixed at 0.5 | 0 | 0.009881 | 0.000267 | 0.003862 |
| Neural | 0.009748 | 0.000372 | 0.003732 | 0.000539 |

The base has a constant normal and affine roughness. Fixing the network's internal frost leaves its outer gate active. Roughness then remains affine at each site. Scaling the two slopes and renormalizing the normal still gives some drift. Both controls changed less than the network. Both missed more of the analytic change.

| RMS error with a one-code shift | Roughness | Normal |
|---|---:|---:|
| Base | 0.00026845 | 0.00010466 |
| Internal frost fixed at 0.5 | 0.00026845 | 0.00010427 |
| Neural | 0.00001092 | 0.00001484 |

The [full report](codes.txt) includes worst patch RMS for each case set. For example, the largest neural normal error over all shifts was 0.001635 and the largest for one-code shifts was 0.00002414.

## What is held fixed?

This is a **conditional material check**. The target receives the same four codes as the candidate and is allowed to change with them. In the main storm comparison, the physical reference for a given history stays fixed across schedules. There, change caused by a different numerical update is undesirable. These are different targets. A good material can faithfully reproduce a change introduced by an inaccurate state predictor.

The input grid weights all valid code quadruples equally. It uses one phase of the synthetic material, fixed full coverage and no photographs. This comparison excludes the fitted lookup and makes no claim that a network is needed, that any discrepancy is visible, or that a particular code sequence occurs in the game.

## How to check nearly seven million cases

Run `python penalties/codes.py`. For N codes, shift k allows N−|k| starting points per history. Summing their squared counts gives (2N³+N)/3. At a fixed shift form the patch increments Z. Each drift is a difference of two increments. Summing squared distances over all ordered pairs gives twice the group size times the sum of squared deviations from the group mean. We use that identity for the pooled result and a centred Gram matrix for the maximum.

The independent check groups quadruples by x+v = y+u and compares sums F(x)+F(v) against F(y)+F(u) by direct subtraction, preserving multiplicities. It also constructs adjacent contrasts explicitly. Both counts, mean squares and maxima agreed within 1e−10. Scalar material evaluations, affine controls, the two roughness nulls and the [single-step bound](Codes.md) passed. A computed zero in the tables is shown to report precision.
