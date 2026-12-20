# Detecting a contact effect takes less precision than ranking two materials

**Both the neural material and the fitted table beat a model that ignored contact, even if the two reference images shifted together by up to 2.5 mm per axis.** That held for roughness and shading normals at eight seconds in the synthetic replay. The same registration tolerance allowed either material to beat the other on each channel.

At exact registration the table had smaller errors on both channels. The common displacement needed to allow a tie was about 0.288 mm for roughness and 0.034 mm for normals. These distances describe a scoring calculation on the simulated grid. They are neither camera specifications nor thresholds for human vision.

[Protocol published before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/50cfea675e6ae75192470d6585c1f606cb07afd6/shift/Plan.md) · [All bounds and crossing brackets](results.txt) · [Original film experiment](../contact/README.md)

![In the eight-second replay, a common offset of 2.5 mm preserves both materials' advantage over omission. Separate offsets can reverse their normal comparisons with omission.](limits.svg)

## Why moving both images together matters

We compare the predicted change after stamping with the reference change, always subtracting the unstamped branch from the stamped one. Moving both reference images together preserves their correspondence. Moving them separately can introduce a difference even where contact changed nothing. In either case both models face exactly the same candidate reference.

At eight seconds, the following intervals cover the difference in mean squared error for **shading normal changes** at 2.5 mm per axis. Values are first method minus second, multiplied by 10⁶ and rounded outward. A negative interval favours the first method everywhere. An interval spanning both signs means either ranking is attainable.

| Comparison | Shared shift | Separate shifts |
|---|---:|---:|
| Neural minus omission | [−292.22, −56.90] | [−358.77, 9.51] |
| Table minus omission | [−292.26, −56.09] | [−359.58, 11.22] |
| Neural minus table | [−2.54, 0.42] | [−3.34, 1.22] |

With separate translations neither material has a guaranteed advantage over omission for normals. Both still have that advantage for roughness. Allowing independent offsets at every site relaxes the reference further. Those configurations need not correspond to any single camera.

At twelve seconds the unstamped field is constant. Its translation makes no difference. Shared and separate translations then give identical bounds for every comparison. Both methods still beat omission on both channels at 2.5 mm with either translation model. The table's ranking against the network can reverse. All comparisons tie at two seconds before stamping, at fourteen seconds following removal and at sixteen seconds after eviction.

## How to read a crossing

We keep the 165 interior sites fixed, including clear sites. The remaining sites supply the one-cell interpolation margin. Each prediction is fixed at a site. The target is a bilinear average of recorded components, with no normalization of the average normal. One grid spacing is 10 mm. Results depend on this representation, the constructed histories and a squared loss. They do not validate the material against physical contact.

The [report](results.txt) lists the first and second methods in subtraction order. A bracket i:j means the original ranking is strict at i/1,048,576 of a spacing but a tie is possible by j/1,048,576. The endpoints are adjacent. `through_one` means the ranking held throughout the tested interval, and `tie` means there was no initial preference. The three pairs of columns give intervals and signs at zero, a quarter and one full spacing. They are worst cases over continuous shift sets. No distribution over camera errors is assumed.

## Verification

A [separate numerical check](Precision.md) found that perturbing each reference component by up to 10⁻¹² preserved all 28 crossing brackets with the predictions fixed.

Run these commands at the repository root.

```sh
python -B shift/test_geometry.py
python -B shift/measure.py
python -B shift/audit.py
python -B shift/figure.py
python -B shift/test_report.py
```

The [scorer](measure.py) first recovers the original 221-site mean distances and checks the analytic reference. The [integer calculation](geometry.py) bounds the difference in squared losses using the linear dependence on the reference. A [floating point check](direct.py) resamples both branches independently and subtracts the losses directly at all 81 vertex combinations. An [independent integer replay](audit.py) interpolates differences of losses computed at whole-cell translations. It agrees on 270 intervals and both endpoints of all 28 finite brackets. Exact arithmetic applies to the supplied binary endpoint values. It cannot remove uncertainty in the endpoints themselves.
