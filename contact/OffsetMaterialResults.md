# Does the offset cancel after shading?

The [protocol](OffsetMaterialPlan.md) compares stamped minus omitted at seven seconds with and without the common 1/16 mm offset. RMS and maxima use all 221 sites. The subgroup counts sites that were dry without the stamp and wet with it before the offset. The last column counts sites where the roughness and normal contrasts both changed by more than 10⁻¹².

| Order | Material | Channel | RMS | Maximum | Changed / ellipse | Changed / subgroup | Both / ellipse |
|---|---|---|---:|---:|---:|---:|---:|
| stamp first | neural | roughness | 0.002787998069 | 0.012999275881 | 73 / 73 | 30 / 30 | 73 / 73 |
| stamp first | neural | normal | 0.001165282908 | 0.007309018755 | 73 / 73 | 30 / 30 | 73 / 73 |
| stamp first | analytic | roughness | 0.002778414700 | 0.012759958787 | 73 / 73 | 30 / 30 | 73 / 73 |
| stamp first | analytic | normal | 0.001203389624 | 0.007971170697 | 73 / 73 | 30 / 30 | 73 / 73 |
| stamp first | linear | roughness | 0.000000000000 | 0.000000000000 | 0 / 73 | 0 / 30 | 0 / 73 |
| stamp first | linear | normal | 0.000000000000 | 0.000000000000 | 0 / 73 | 0 / 30 | 0 / 73 |
| wash first | neural | roughness | 0.003678385257 | 0.012999275881 | 73 / 73 | 30 / 30 | 73 / 73 |
| wash first | neural | normal | 0.001508286764 | 0.007309018755 | 73 / 73 | 30 / 30 | 73 / 73 |
| wash first | analytic | roughness | 0.003676307848 | 0.012759958787 | 73 / 73 | 30 / 30 | 73 / 73 |
| wash first | analytic | normal | 0.001590532036 | 0.007971170697 | 73 / 73 | 30 / 30 | 73 / 73 |
| wash first | linear | roughness | 0.000000000000 | 0.000000000000 | 0 / 73 | 0 / 30 | 0 / 73 |
| wash first | linear | normal | 0.000000000000 | 0.000000000000 | 0 / 73 | 0 / 30 | 0 / 73 |

The neural comparison met the two-order majority criterion. The test measures numerical sensitivity and does not assess visibility.

Run `python contact/offset_material_score.py` from the repository root.
