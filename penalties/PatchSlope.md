# Smaller normals and lower highlight error on a bounded patch

We replaced three unsigned normal bytes with two signed slope fields. Even at six bits per slope, the smaller record gave lower RMS and lower peak directional error on both materials than the 32-bit baseline. At 24 bits, using eight bits for each slope and eight for roughness won on both measures among the tested allocations.

| Normal / roughness | Bits | Neural RMS | Neural peak | Analytic RMS | Analytic peak |
|---|---:|---:|---:|---:|---:|
| XYZ8 / 8 | 32 | 0.67014 | 26.09632 | 0.66980 | 26.09632 |
| XY8 / 8 | 24 | 0.67016 | 26.09676 | 0.66982 | 26.09676 |
| Slopes 6 / 8 | 20 | 0.15394 | 10.00405 | 0.15508 | 10.94648 |
| Slopes 7 / 8 | 22 | 0.10554 | 6.97375 | 0.10742 | 6.91357 |
| Slopes 6 / 12 | 24 | 0.13538 | 9.69693 | 0.13618 | 10.53015 |
| Slopes 7 / 10 | 24 | 0.08249 | 6.81669 | 0.08410 | 6.75651 |
| Slopes 8 / 8 | 24 | 0.07755 | 4.96916 | 0.07826 | 4.91577 |

Each row covers 218 full-coverage frost codes, four phases, 16 sites and 33 [light directions](PatchLightPlan.md), or 460,416 comparisons per material. The reference is each material's own floating response. The analytic material is a separate case. No error is measured against a real surface.

The two unsigned formats had their largest error at zero frost under overhead light. An unsigned byte mapped linearly to [−1,1] cannot represent zero. The reconstructed flat normal tilts slightly even before the frost appears. Signed slopes represent zero exactly and concentrate their other values inside the known ±0.21 range. This comparison changes both the range and the zero convention. It cannot attribute the gain to slopes alone.

With eight bits per slope and exact roughness the neural RMS was 0.04052. With exact normals and eight-bit roughness it was 0.06759. The joint result was 0.07755. The two errors interact through the specular response.

These are logical field widths before alignment, texture compression and metadata. The slope bound comes from the fixed material formula. Arbitrary normals can violate it. Equal weighting, direct overhead lighting and no spatial filtering can give sharp highlights considerable influence.

[Plan](PatchSlopePlan.md) · [Calculation](patch_slope.py) · [Scalar material and lighting check](test_patch_slope.py) · [Results](patch-slope.txt)

Columns give material, normal format, roughness bits (0 means exact), maximum normal angle in degrees, response RMS, maximum absolute response error and a maximizing phase, frost byte, site and light. Sites and lights start at zero. We then [varied the range and zero convention separately](PatchZero.md).
