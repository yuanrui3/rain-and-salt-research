# A smaller frost error can leave the peak highlight error unchanged

At the [full-coverage witness](PatchGuard.md), the target frost byte is 33. The displacement guard moved the decoded byte from 35 to 34. We evaluated each material against its own response at 33. The same triple occurred twice and was counted once.

| Material | Output | Original RMS | Guarded RMS | Original peak | Guarded peak | Guard worse / tied / better |
|---|---|---:|---:|---:|---:|---:|
| Neural | Float | 0.10168 | 0.05234 | 0.78948 | 0.40402 | 0 / 0 / 2112 |
| Analytic | Float | 0.10155 | 0.05228 | 0.79061 | 0.40457 | 0 / 0 / 2112 |
| Neural | Packed | 0.12075 | 0.10505 | 3.99758 | 3.99758 | 0 / 1353 / 759 |
| Analytic | Packed | 0.13518 | 0.10819 | 3.99758 | 3.99758 | 15 / 1221 / 876 |

The table gives absolute error in the [specified specular response](PatchLightPlan.md) with both normal and roughness varying. Each row covers four phases, 16 fixed sites and 33 light directions with equal weights. Float and packed targets differ. Packed normals are renormalized after decoding. Counts use an absolute tie tolerance of 1e−10.

At phase 251, site 8 under overhead light, both materials produced a packed target response of 8.36495. Both approximations decoded to the same normal and roughness and gave 4.36737. Varying only normals across the grid still gave a peak error of 3.80585. Varying only roughness gave 0.85243. These effects need not add.

All 15 increases for the packed analytic material occurred at phase 0, site 8. At direction 16 the target was 0.00336052. The original approximation gave 0.00318219 and the guarded one gave 0.00372103. The guarded normal matched the target there. The original normal offset partly canceled the roughness error. This illustrates why testing the two channels separately can miss a reversal.

An independent scalar calculation caught a site and phase ordering error in the first packed diagnostic. Restoring the axes changed the locations reported for the largest paired differences. All aggregates were unchanged. The check now compares every joint response error to the independent calculation.

This is a selected synthetic case with a single view and ideal directional lights. The linear response can exceed one. It excludes filtering, exposure and display mapping. Neither the size of the peak nor the count of increases establishes visibility in a game or fidelity to a measured material.

[Calculation](patch_light.py) · [Independent check](test_patch_light.py) · [Results](patch-light.txt)

Rows list material, pipeline, varying channels, guarded RMS and peak, original RMS and peak, then worse, tied and better counts. Joint rows append phase, zero-based site, direction (overhead first, then rings in plan order), and maximum guarded minus original absolute error. A negative maximum means every case improved. We also [widened the overhead light](PatchDisk.md) at the shared packed peak.

[Local sensitivity](PatchPanel.md) compares the four rings as measurements of normal slopes and roughness.
