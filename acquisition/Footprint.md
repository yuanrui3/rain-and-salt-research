# A registration error that survives four lights but disappears under averaging

We followed the [fixed spatial test](Spatial.md) with two weather histories, one and four solver steps and continuous frost. We swapped adjacent rows in both four-step images only. The swap preserves every branch's joint distribution of normal and roughness. We measured how much it changes the signed history contrast (AB minus BA) at four steps relative to one. All values are RMS differences from the correctly registered path. Images average intensities **after** shading, over every cyclic origin and four lights.

| Height × width | Analytic tile | Neural tile | Analytic grid | Neural grid |
|---|---:|---:|---:|---:|
| 1 × 1 | .001906938 | .001882175 | .004851977 | .004849668 |
| 2 × 2 | 0 | 0 | .001327729 | .001329227 |
| 3 × 3 | 0 | 0 | .000910418 | .000909798 |
| 2 × 3 | 0 | 0 | .000988599 | .000989165 |
| 3 × 2 | .000317823 | .000313696 | .001195956 | .001195297 |

Every nonzero cell exceeded 1e−10 under each lamp separately. On the repeated tile the registered normal error (vector length) was .005438220 analytic and .005369826 neural. Roughness error was .000425150 and .000428266 respectively. The nonrepeating grid is a control against attributing the exact zeros to either material model.

## Why switching lamps cannot recover this pattern

For any one spatially uniform lamp, let d be the four-step history contrast at the second surface coordinate minus that at the first. With the same tangent frame everywhere, the error repeats this block.

```
 d  −d   0
−d   d   0
```

Every two successive rows cancel. Every three successive columns sum to zero. Either property hides the fault even as d changes with lighting. A 3 × 2 box leaves one row after cancellation. Two of three column offsets have nonzero sum when d differs from zero. Dividing by six gives exactly one sixth of the unpooled RMS.

For a general scalar image on this 12 × 12 periodic grid, an axis average of length m kills frequency k when k is nonzero and 12 divides mk, by summing the complex geometric series. Either axis can kill a mode. The two square boxes separately lose 23 and 44 dimensions. Together they still miss (6,4), (6,8), (4,6) and (8,6). Either rectangular probe restores two dimensions. Both restore all four. Explicit matrix ranks agree at tolerance 1e−10.

Run `python acquisition/spatial.py` for the [full report](spatial.txt). Scalar state and material checks, direct cyclic pooling, signed differences, identity and swap reversal passed. This is an existence example under known alignment. Full rank for scalar images says nothing by itself about noise sensitivity, material inversion or real camera performance.
