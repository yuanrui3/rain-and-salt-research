# Why the table can be closer on both schedules and worse on their difference

This retrospective calculation uses only the [matched material scores](results.txt). The entire grid contains both orders of every schedule pair. The one-code subset also contains both orders. Therefore the two arrays of signed contrast errors have the same pooled mean squared length. Individual cases need not have equal errors.

Let e and f be the two signed errors in the history contrast, one per schedule. Each is a scalar for roughness or a vector for normals, indexed by case and site. Average both squared lengths to get C. Write G for the mean inner product between e and f. The squared error in the change of contrasts is

    D = mean ‖f − e‖² = 2C − 2G.

When C is positive, G/C is the cosine between the two complete error arrays because their norms agree. This measures the directional alignment of the two error arrays. It is neither the angle between surface normals nor an average of local cosines. With unequal schedule weights or a case set lacking exchange symmetry, check the norms directly before calling this quantity a cosine.

| Case set | Channel | Network cosine | Table cosine | 2ΔC | −2ΔG | ΔD |
|---|---|---:|---:|---:|---:|---:|
| All | Normal | 0.72386 | 0.54988 | −268.135 | +330.789 | +62.654 |
| All | Roughness | 0.64177 | 0.54261 | −375.868 | +242.288 | −133.580 |
| One-code | Normal | 0.99986 | 0.99933 | −450.165 | +450.687 | +0.522 |
| One-code | Roughness | 0.99979 | 0.99845 | −546.558 | +546.462 | −0.096 |

Differences are table minus network in billionths of squared error. The cosines have no units. Entries round separately.

For normals, the table reduced the error of the contrast under each schedule on average. But the network’s errors shared more across schedules, so subtracting the two contrasts cancelled more error. The difference in cancellation outweighed the table’s advantage. For roughness, the table’s reduction in contrast error outweighed the change in cancellation.

The one-code normal comparison illustrates the scale of the effect. Both cosines exceed 0.999. The final difference is only 0.522 billionths, obtained by adding two contributions of opposite sign each exceeding 450 billionths in magnitude. None of these scores establishes visibility or frequency in natural weather.

The [calculation](check_alignment.py) checks the signs, rounding and both schedule norms on invented arrays. For the summary it reconstructs the inner product independently from the history and interaction components. Allowing each printed contrast and drift loss to move by 10⁻¹⁵ leaves the displayed precision unchanged. This allowance checks arithmetic sensitivity only. Run `python -B material-modes/check_alignment.py` from the repository root.

## What can cancel on the full grid?

At one site write r(i) for the material error at code i, with n codes starting at zero. Fix a positive history gap h. The two starting codes independently range over 0 through n − h − 1 on the full grid. Each contributes an increment r(i + h) − r(i). Summing the dot products over all ordered pairs of starts gives the squared length of the sum of increments. The interior terms telescope. Negative gaps give the same total and zero gaps contribute zero. Thus before averaging over sites,

    G = (2 / number of cases) Σₕ ‖Σᵢ [r(n − 1 − i) − r(i)]‖²,

where h runs from 1 through n − 1 and i from 0 through h − 1. Only the differences between reflected codes enter this expression. In particular, any error symmetric under code reversal gives G = 0, even if its contrast error is large. Conversely, if G = 0, every partial sum vanishes, so consecutive sums show that every reflected pair agrees. This argument applies to the **raw inner product G**. The normalized cosine also depends on C.

The one-code subset breaks independence of the two starts at fixed history gap. For example, the symmetric scalar errors (0, 1, 0) give G = −1/2 there. Instead, use the [increment representation](../penalties/Codes.md). At fixed positive unit shift, the two history codes vary independently, so D is twice the population variance of the adjacent increments, using mean squared distance to their mean for vectors. The negative shift gives the same result. These identities describe the sampling design. Aggregate scores cannot locate a particular material defect on the patch.

## Does cancellation also explain the weather experiment?

The [weather experiment](../article/ShortPaper.md) varies the training penalty and holds the neural material fixed. Here the reference contrast is identical under both schedules. Subtracting the errors therefore gives the predicted change itself. On the code grid above, the target contrast can change, so we have to subtract its change too.

This retrospective check uses only the [printed scores](../penalties/weather.txt) for the original 164 synthetic pairs. Differences below are **higher minus lower penalty** in billionths of each row’s squared units. Thickness uses mm². The mean distance column gives the direction of the original accuracy measure, before squaring. The rows have different units and should be read separately.

| Channel | Mean distance | 2ΔC | −2ΔG | ΔD |
|---|---|---:|---:|---:|
| Thickness | Higher | +38.6 | −286.3 | −247.7 |
| Roughness | Lower | −41.5 | +197.9 | +156.3 |
| Normal | Higher | +1.0 | +3.1 | +4.1 |

The higher penalty made thickness contrast estimates slightly less accurate under both distance measures. Their shared error grew enough that the change between schedules got smaller. Roughness showed the opposite pattern. For normals, both terms increased squared drift. This is an accounting identity. It cannot identify a physical cause or establish a visible difference.

The [scoring code](../penalties/study.py) divides each signed sum by four, half the scale of the training projection. Its printed history and interaction RMS values H and I give C = 4(H² + I²), G = 4(H² − I²) and D = 16I². The schedules need not have equal error norms here. We make no cosine claim. The [check](weather_check.py) allows half a unit in each score’s last decimal and checks the separate drift column. Entries round independently. For example, varying H and I alone lets the roughness term 2ΔC straddle −41.515. Requiring the same I to agree with the printed drift places that term strictly between −41.515 and −41.514.
