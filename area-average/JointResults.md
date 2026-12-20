# Simultaneous light reduced the gap but did not reverse the unanimous rankings

**No fixed mixture of the seven selected planar lamps, or of the three selected off-plane lamps, reversed the drift ranking.** Under each of these ten lamps separately, the higher training weight had increased drift in the predicted light response to weather order. The smallest increase over either set of mixtures was strictly positive. The two sets were tested separately.

[Design published before computing mixtures](https://github.com/yuanrui3/rain-and-salt-research/blob/9d3d6ed6e9a069e61e1c2b4508d658f4ab658a81/area-average/JointLamps.md) · [Exact scores and weights](joint.txt) · [Original light comparison](StormResults.md)

## What changes when the lamps shine together?

At the same site, changing the schedule can increase the wet-first minus dry-first intensity under one lamp and decrease it under another. Adding signals before measuring drift allows these changes to cancel. Averaging squared drift after evaluating each lamp separately removes that possibility. We compared the two operations on the same 164 synthetic weather pairs and the same 16 sites. Each mixture kept a single set of nonnegative weights summing to one across all sites, schedules, histories and methods.

The gap is the higher weight's mean squared drift minus the lower weight's mean squared drift, in units of 10⁻⁹ squared signal. The first three numeric columns add lamp signals before scoring. The last column averages separate scores with equal lamp weights. All sites retain their individual measurements.

| Lamps | Minimum | Maximum | Uniform together | Uniform separately |
|---|---:|---:|---:|---:|
| Planar 2–8 | +12.586 | +483.121 | +139.242 | +222.685 |
| Off-plane 9, 10, 12 | +57.591 | +432.445 | +135.953 | +201.905 |
| All planar | −1.939 | +483.121 | +106.830 | +194.609 |
| All off-plane | −1.751 | +432.445 | +76.598 | +150.991 |

The planar minimum in the first row put about 1.245% on lamp 4 and 98.755% on lamp 8. It was just below the best individual gap of +12.620. At that mixture, RMS drift rose from 0.000263 to 0.000286. In the second row lamp 12 alone attained the minimum. RMS drift rose from 0.000398 to 0.000465. Lamps 5 and 9 respectively gave the maxima.

The last two rows restore lamps 1 and 11, which already favoured the higher weight separately. The negative minima therefore do not show a reversal among lamps that agreed. With all planar lamps available, mixing about 96.958% of lamp 1 and 3.042% of lamp 8 went slightly below the lowest individual gap of −1.924. In the full off-plane set both extrema occurred under individual lamps. Neither full set exceeded its highest individual gap.

## Accuracy can move in the other direction

We scored contrast errors at the same drift witnesses against the fixed reference. We did not choose mixtures to improve accuracy. At the two primary minima, mean squared contrast error **fell** by 14.732 and 27.583 in the same units even as drift increased. At the two primary maxima it rose by 361.602 and 304.033. The ranking for timing sensitivity alone does not determine which prediction is closer to the reference.

## Does averaging the lamps change which model is more accurate?

**For the four off-plane lamps the ranking switched.** With equal weights, averaging the four squared errors favoured the lower training weight. Averaging the four light signals first and scoring the result favoured the higher weight. The planar lamps favoured the lower weight both ways. Both groups still showed more drift at the higher weight.

This is a follow-up calculation on the recorded uniform mixtures. All columns show higher minus lower mean squared contrast error in units of 10⁻⁹ squared signal. A negative number favours the higher weight. The first column measures each lamp separately. The next two columns explain the last column, which measures simultaneous lighting. Values are rounded independently.

| Lamps | Separate | Midpoint | Timing | Together |
|---|---:|---:|---:|---:|
| Planar 2–8 | +59.995 | −29.702 | +34.811 | +5.109 |
| Off-plane 9, 10, 12 | +75.240 | −49.897 | +33.988 | −15.909 |
| All planar | +52.252 | −24.577 | +26.708 | +2.131 |
| All off-plane | +55.869 | −31.416 | +19.149 | −12.266 |

For each site and weather pair, the midpoint is the mean of the early and late predictions of the weather contrast. The squared error of this midpoint plus a quarter of the squared drift equals the mean squared error over the two schedules. With simultaneous light, the higher weight moved the midpoint closer to the target on average in all four rows. Only in the two off-plane rows did this improvement outweigh the added timing error.

Individual lamps already disagreed about accuracy. The switch concerns two ways to combine the same observations. Neither model changed, and the mixture was never fitted to error. We checked [all twelve recorded mixtures](verify_midpoint.py) by averaging the schedules within each history before subtracting histories and by reconstructing the separate losses directly from the endpoints. Run `python -B area-average/verify_midpoint.py` and `python -B area-average/test_light_claims.py` from the repository root.

## Verification

We enumerated 127, 7, 255 and 15 nonempty supports in table order. There were 17, 3, 19 and 4 feasible stationary candidates, including vertices. No restricted system was singular. The [bordered calculation](faces.py) and [independent last-coordinate elimination](determinant.py) agreed exactly. We checked every reported mixture by combining the binary intensities as rationals before forming contrasts. The RMS differences at all twelve reported witnesses exceeded 10⁻⁹ in magnitude. The [records](joint.txt) include separate method scores, both RMS values, exact weights and the accuracy comparison.

Run `python -B area-average/test_faces.py`, `python -B area-average/test_determinant.py` and `python -B area-average/test_joint.py` for the synthetic controls. Run `python -B area-average/joint.py` and compare stdout with the records. Run `python -B area-average/verify_joint.py` to check them.

The primary subsets were selected by previously observed single-lamp signs. These bounds concern the computed binary signals under a linear lighting proxy, with no camera calibration. They do not cover mixtures between the two sets, changing weights over a scene, natural illumination frequencies or visibility.
