# Does the road sensor label the instant the camera saw?

A camera can see a wet road before a vehicle's sensor reaches it. Matching the location by integrating vehicle speed solves only part of the registration problem. The water film may also change during the delay. In the example below a later point reading pins down the earlier wetness category at one point, while the mean over a short segment can be on either side of the same threshold.

## Evidence from the acquisition design

[Cordes et al., RoadSaW, §§3.2–3.4 and Table 2](https://openaccess.thecvf.com/content/CVPR2022W/WAD/papers/Cordes_RoadSaW_A_Large-Scale_Dataset_for_Camera-Based_Road_Surface_and_Wetness_CVPRW_2022_paper.pdf) describe associating camera patches with later readings from a vehicle-mounted MARWIS using timestamps and integrated speed. The published split keeps sequences together. The [dataset page](https://viscoda.com/index.php/en/downloads-en/roadsaw-dataset) lists several patch sizes and distances. Neither the nominal distance to the vehicle nor the reported 1 µm resolution establishes a time delay or error interval for an individual observation.

Their labels depend on the substrate. Using the thresholds in Table 2, an invented reading of 55 µm is very wet on asphalt, wet on basalt cobbles and damp on concrete. Pooling those labels as a single numerical film scale would discard information. All calculations below are illustrative. No dataset files or recorded readings were used.

## When can the earlier state be determined?

Consider a nonnegative film height h at points p = (x,t) along the road. Suppose independent calibration justifies the bound

    |h(p) − h(q)| ≤ d(p,q) = A |x_p − x_q| + B |t_p − t_q|.

Here A has units of micrometres per metre and B has units of micrometres per second. Assume each reported interval [lᵢ,uᵢ] contains the film height at its known point pᵢ. Check 0 ≤ lᵢ ≤ uᵢ and lᵢ ≤ uⱼ + d(pᵢ,pⱼ) for every ordered pair. A violation rules out a common field under these assumptions.

When the checks pass, compute

    L(q) = max(0, maxᵢ [lᵢ − d(pᵢ,q)])
    U(q) = minᵢ [uᵢ + d(pᵢ,q)].

Every feasible value lies in [L(q),U(q)]. Both limits can occur. Each function is a maximum or minimum of terms satisfying the same rate bound. At a reading, its own term enforces one side of the interval and pairwise consistency enforces the other. Convex combinations of L and U attain every intermediate value. This is the familiar [McShane–Whitney extension argument](https://lmcs.episciences.org/6105/pdf) applied to interval constraints. Several chosen query values need a joint consistency check. Separate membership in their marginal intervals is insufficient.

## Worked examples

Suppose the sensor reads exactly 55 µm and the same point is observed earlier at a constant speed of 10 m/s. Choose illustrative along-path distances to the sensor and B = 4 µm/s. No independent physical calibration is implied.

| Distance travelled | Delay | Possible film at camera time | Asphalt | Concrete |
|---|---:|---:|---|---|
| 7.5 m | 0.75 s | 52–58 µm | Very wet | Damp |
| 30 m | 3 s | 43–67 µm | Wet or very wet | Damp or wet |

At the shorter delay, replacing the exact point reading with an observation 0.25 m away with interval [54,56] µm and A = 8 µm/m gives [49,61] µm at the query. Both classifications become ambiguous. Conversely, a second exact reading of 54 µm one second after the image at the original point narrows the three-second example to [50,58] µm. The lower boundary of the very wet class on asphalt is inclusive.

Two camera times can also share a constraint. If the sensor reads 55 µm at one second, the same point could have been at 51 µm at time zero or at 58 µm at 0.25 s. It could not have taken both values on that trajectory. They differ by 7 µm over an interval allowing only 1 µm of change.

## What if the image averages a road segment?

For one exact point reading m, place the sensor at x = 0 and let the earlier target be a uniformly weighted road segment from −r to r at lag τ ≥ 0. Under the same one-dimensional assumptions the possible mean heights are bounded sharply by the means of L and U. Each envelope is feasible over the entire segment at once. Set b = m − Bτ and take r > 0, A > 0. The upper endpoint is m + Bτ + Ar/2. For the lower endpoint integrate max(0, b − A|x|), giving

| Regime | Lower endpoint of the mean |
|---|---:|
| b ≤ 0 | 0 |
| 0 < b < Ar | b²/(2Ar) |
| b ≥ Ar | b − Ar/2 |

With m = 55 µm, τ = 0.75 s, r = 0.8 m, A = 8 µm/m and B = 4 µm/s, the point interval [52,58] becomes [48.8,61.2] µm for the segment mean. The asphalt threshold at 50 µm is now inside the interval. This example assumes a uniform line segment. It does not establish the weights of an image, the support of an instrument or a wetness label for an entire image.

## What the test can support

For a future evaluation, save the acquisition intervals, surface identifier, trajectory, calibrated spatial footprints and the actual light and camera geometry. Hold out complete sequences. An earlier label is identifiable under this model only when the whole interval lies within one substrate-specific class. A later reading also cannot serve as an input to a forecast issued before it arrived.

The point calculation does not equate a whole image patch with a point reading. Unknown footprints, unbounded jumps from splashes, changing substrates or unknown acquisition times require a different model or withholding that comparison. A scalar water-film reading alone cannot validate the shading normal, roughness or realism of the rendered road.

Run `python observability/road_bounds.py` for the [code](road_bounds.py). The independent lattice check exhausts 1,944 combinations of three integer observation intervals and two rates on a two-by-two space-time grid. It found 420 infeasible inputs and matched the entire feasible integer set in every other case. Each observed upper limit is at most two and each edge allows a change of at most two, so enumerating unknown values through six includes all candidates. This checks the implementation on a small grid. It does not estimate real-world ambiguity rates. A separate calculation splits the two segment envelopes at every change in slope and integrates each linear piece with exact rational arithmetic. It reproduced both mean limits in 567 configurations, including the zero-height transition.
