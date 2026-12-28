# What survived the roughness match?

[Thirteen different-code pairs](PatchStorm.md) returned the same 48 roughness bytes in each material. Checking membership showed that the two sets were identical. **Ten of those pairs still differed before rounding.** The other three had zero coverage on both branches. [A cold continuation](PatchReturn.md) later separated even these three. Their roughness was fixed by the material gate regardless of frost code.

The comparison uses 98 different-code pairs from the [164 selected synthetic training pairs](PatchSource.md). A single current reading per centre left 16 pairs tied under reference coverage and six under unit coverage in each material. Adding one alternative on each side reduced those counts to 13 and zero respectively. The alternatives change the frost code while holding each branch's gate fixed.

## Where information was lost

Of the 13 triples that matched across the patch, three pairs had two positive gates, seven had one and three had none. Just two pairs had equal coverage bytes. The observation includes roughness alone. Knowing the coverage byte could therefore distinguish additional histories.

| Statistic over the 13 pairs | Neural | Analytic |
|---|---:|---:|
| Median maximum difference, byte units | 0.027545 | 0.027530 |
| Largest difference, byte units | 0.111058 | 0.111104 |
| Pairs matching at 10 / 12 / 16 bits | 10 / 9 / 5 | 10 / 9 / 5 |
| Smallest fraction of matching threshold shifts | 0.701086 | 0.700751 |
| Median fraction of matching threshold shifts | 0.972455 | 0.972470 |

The continuous difference is the maximum over the 16 centres and three alternatives, multiplied by 255. Both minima were zero. Three pairs in each material were within the 10⁻¹⁰ tolerance and matched at every threshold shift. Five pairs still matched at 16 bits, including the three with no coverage. The precision counts are computed separately because changing bit depth also moves the rounding boundaries.

## Shared rounding threshold

Use floor(255r + u) for every reading in both histories, with one common u in [0,1). For two unrounded byte values x ≤ y, a boundary integer b separates the readings when b−y ≤ u < b−x. Intersect these intervals with the unit interval, take their union over all readings and subtract its length from one. This measures sensitivity to a common threshold. It does not specify how likely a camera is to produce these observations.

The [independent check](test_patch_collision.py) reconstructs the material with scalar arithmetic and sweeps the intervals between all breakpoints. The study compares roughness alone on a previously inspected sample. Identical bytes give no evidence of physical recovery or indistinguishable rendered images.

[Plan](PatchCollisionPlan.md) · [Calculation](patch_collision.py) · [Results](patch-collision.txt). Gap and shift rows contain minimum, median, maximum and the count within tolerance or at full agreement, respectively.
