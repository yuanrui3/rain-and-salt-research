# Equal material scores can hide different locations

The [forecast study](README.md) compares the change from parked to idling at 64 fixed points. A correct mean alone cannot certify that the responses came from the intended points. We tested the scoring code with invented responses on a single night out of 512. The [test](test_locations.py) replaces the material evaluator, leaving the forecast scorer and the mapping from surface coordinates to array positions intact. No trained model is evaluated here.

In the rain-first order, both normals start at (0,0,1). The reference ends at (−.6,0,.8) and the prediction at (.6,0,.8). Roughness increases by .75 and .25 respectively. In the cold-first order the reference stays unchanged and the prediction repeats its rain-first change. Each change affects one point. All other action responses vanish.

| Reference and predicted point indices | Rain-first normal error sum | Cold-first normal error sum | Rain-first roughness error sum | Cold-first roughness error sum |
|---|---:|---:|---:|---:|
| 17 and 17 | 1.2 | √0.4 | .5 | .25 |
| 23 and 23 | 1.2 | √0.4 | .5 | .25 |
| 17 and 23 | 2√0.4 | √0.4 | 1 | .25 |

At one point the rain-first normal error is the distance between the two changes. At separate points the error is the sum of their lengths. Each length is √(.6²+.2²). For each metric, add its two columns and divide by 65,536 to obtain the pooled mean over nights, orders and points. Moving only the prediction doubled the rain-first roughness sum but increased its pooled mean by just .5/65,536.

## When even a one-sided change is invisible

A common permutation of points merely permutes the discrepancies. Moving only the prediction can also preserve the mean. If the reference response is zero everywhere, any permutation preserves the sum of predicted change lengths.

Even two nonzero responses can give this result. Let a=(0,0,1) and b=(.6,0,.8). The reference moves from a to b and the prediction from b to a. At one point the distance between these changes is 2√0.4. At separate points it is √0.4 twice. This construction requires different starting normals. Two opposite nonzero changes from the same unit normal would make that normal the midpoint of two different unit vectors, which has length below one. Reversing roughness transitions between .2 and .6 likewise preserves the sum.

We separately reconstructed the indexed coordinates from the stratified sampling rule, rejected a missing, duplicated or swapped point, and verified the signed changes by location before comparing the summaries. This checks array identity under the specified sampling rule. It cannot establish registration to a physical surface, visible image quality or the accuracy of a forecast.
