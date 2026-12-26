# Diffuse response to the seven-second offset

The [protocol](OffsetLightPlan.md) averages squared projections over the 73 stamped sites and a 45-degree cone. D uses continuous normals and Q uses decoded bytes. The gap is RMS(Q−D) minus RMS(D). The bound is the minimum guaranteed lamp dot product.

| Evaluator | Order | Material | Bound | RMS D | RMS Q | RMS error | Gap | Dominates |
|---|---|---|---:|---:|---:|---:|---:|---|
| Primary | stamp first | neural | 0.628022021460 | 0.000749121912 | 0.002566673401 | 0.002452980680 | 0.001703858768 | yes |
| Independent | stamp first | neural | 0.628022021460 | 0.000749121912 | 0.002566673401 | 0.002452980680 | 0.001703858768 | yes |
| Primary | stamp first | analytic | 0.624059243931 | 0.000773533394 | 0.002760720215 | 0.002565490491 | 0.001791957097 | yes |
| Independent | stamp first | analytic | 0.624059243931 | 0.000773533394 | 0.002760720215 | 0.002565490491 | 0.001791957097 | yes |
| Primary | stamp first | linear | 0.703174398734 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | no |
| Independent | stamp first | linear | 0.703174398734 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | no |
| Primary | wash first | neural | 0.628022021460 | 0.000965868067 | 0.002674908170 | 0.002434326395 | 0.001468458328 | yes |
| Independent | wash first | neural | 0.628022021460 | 0.000965868067 | 0.002674908170 | 0.002434326395 | 0.001468458328 | yes |
| Primary | wash first | analytic | 0.624059243931 | 0.001017508604 | 0.002918761123 | 0.002556618068 | 0.001539109464 | yes |
| Independent | wash first | analytic | 0.624059243931 | 0.001017508604 | 0.002918761123 | 0.002556618068 | 0.001539109464 | yes |
| Primary | wash first | linear | 0.703174398734 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | no |
| Independent | wash first | linear | 0.703174398734 | 0.000000000000 | 0.000000000000 | 0.000000000000 | 0.000000000000 | no |

Primary neural evaluation met the two-order dominance criterion.

Independent neural evaluation met the two-order dominance criterion.

Evaluator decisions differed in 0 of six comparisons. This synthetic test excludes specular response and perceptual judgments.

Run `python contact/offset_light_score.py`.
