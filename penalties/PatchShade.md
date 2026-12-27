# Can shading hide a two-level frost error?

The five-bit restart produced a two-level roughness difference in **one of 26 grid families** at each of 1.5 and 2 mm/h. Both materials showed the failure. In each condition just one family attained a two-level frost gap, and zero of those families stayed within one byte on every such pair. The same families are reused across conditions. These counts describe worst cases within families, not event frequencies.

| Continuation | Five-bit grid peak frost / roughness / normal component | Peak angle neural / analytic (degrees) |
|---|---|---|
| Original cold | 1 / 1 / 1 | 0.034597 / 0.035979 |
| 1 mm/h | 1 / 1 / 1 | 0.034597 / 0.035979 |
| 1.5 mm/h | 2 / 2 / 1 | 0.069188 / 0.071952 |
| 2 mm/h | 2 / 2 / 1 | 0.069193 / 0.071958 |

Six-bit grid maxima were 1 / 1 / 1 throughout, as were both widths on the 26 original starts. No family exceeded one shading byte in those cohorts. Angles compare unrounded unit normals. Extrema may occur at different sites or times. An [adjacent-code bound](PatchGate.md) extends the shared-mask check to continuous coverage. This tests the continuous synthetic forecast at minute marks with heat and coverage shared. It establishes neither perceptibility nor transfer to another solver, material or engine.

We compared aligned code pairs at the same coverage across 184 minutes, four phases and 16 centres. The independent check enumerates pairs at every minute, reconstructs scalar material tables and checks angles by cross and dot products. It caught an initial error in liquid starts. Passing a duplicate zero to a solid-path shortcut produced incorrect equal pairs. Computing the single liquid trajectory before duplicating it restored pair agreement. The entire aggregate report was byte-identical because those pairs contribute zero error.

[Plan](PatchShadePlan.md) · [Computation](patch_shade.py) · [Verification](test_patch_shade.py) · [Results](patch-shade.txt)

Rows list continuation (half means 1.5 mm/h), material (reference means analytic), bits, original-start flag (0 for grid), peak frost, roughness and normal-component differences, maximum angle in degrees, family count exceeding one shading byte, families reaching two frost levels and the subset always within one shading byte on those two-level pairs.
