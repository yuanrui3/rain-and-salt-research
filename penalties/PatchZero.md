# Narrowing the range mattered more than switching coordinates

The [smaller normal record](PatchSlope.md) changed the coordinate system, range and quantization convention together. Holding the total width at 24 bits, we checked all eight combinations. For both materials, switching from ±1 to ±0.21 reduced both RMS and peak lighting error in every matched comparison, with or without the frost-free cases. The [fixed formula](PatchSlopePlan.md) ensures this narrower range cannot clip the tested normals.

| Bounded slopes | Neural RMS | Analytic RMS | Neural peak | Analytic peak |
|---|---:|---:|---:|---:|
| Signed, all | 0.07755 | 0.07826 | 4.96916 | 4.91577 |
| Unsigned, all | 0.08184 | 0.08204 | 4.54836 | 4.57272 |
| Signed, frost present | 0.07757 | 0.07828 | 4.96916 | 4.91577 |
| Unsigned, frost present | 0.07726 | 0.07747 | 4.54836 | 4.57272 |

For both materials, bounded signed slopes won on RMS over the full grid. Removing just code zero switched that ranking to bounded unsigned slopes. The latter also won on peak error for either selection. Each winner edged the corresponding bounded XY representation by less than 0.000001 RMS or 0.000002 peak for the winning metric. With overhead light omitted, bounded unsigned slopes had RMS 0.00399 and 0.00400 on the neural and analytic materials. These comparisons depend strongly on what gets counted.

At zero frost under overhead light, signed slopes gave absolute error 0.42050. They represent the normal exactly but still round roughness. Unsigned slopes at the same range gave 2.33272. Signed encoding trades one available level for a grid centered on zero, so the two conventions also differ in spacing.

Each sample uses two eight-bit fields plus eight-bit roughness. All comparisons use the original 33 light directions except the explicit overhead exclusion. This measures the response of a fixed synthetic surface without filtering. It cannot choose a production format for surfaces with other slope bounds or illumination.

[Plan](PatchZeroPlan.md) · [Calculation](patch_zero.py) · [Independent check](test_patch_zero.py) · [Results](patch-zero.txt)

Rows give material, coordinates, range magnitude and grid convention. The next three columns give maximum normal angle in degrees, response RMS and peak absolute response error. These repeat after dropping code zero. The final two columns give RMS excluding overhead light and the absolute overhead error at zero frost. A [paired weather test](PatchEffects.md) compares endpoint and contrast errors.
