# A fitted table wins on roughness and loses on normal changes

The network beat two controls in the [previous comparison](Conditional.md). Both controls suppressed changes. We therefore added a stronger control that can follow the frost signal, the [24-knot table](../lookup/Plan.md). The [fixed comparison](Table.md) covers the same 16 registered sites and 6,906,894 ordered quadruples with identical frost contrasts across schedules. Of these, 94,178 shift both inputs by exactly one code in either direction.

## Which method follows the analytic material?

The table had lower roughness error in both sets. The network had lower normal error in both. **The claim that the network wins on both channels fails.** Each entry is the pooled RMS error after subtracting the target's signed drift from the candidate's signed drift. Normal entries measure vector lengths in a common tangent frame.

| Channel and shifts | Base | Internal state fixed | Network | Table |
|---|---:|---:|---:|---:|
| Roughness, all | 0.00988053 | 0.00988053 | 0.00037216 | 0.00007018 |
| Roughness, one | 0.00026845 | 0.00026845 | 0.00001092 | 0.00000480 |
| Normal, all | 0.00387611 | 0.00386221 | 0.00053945 | 0.00059469 |
| Normal, one | 0.00010466 | 0.00010427 | 0.00001484 | 0.00002725 |

The [numeric report](table.txt) also gives the table's own drift and largest patch errors. The earlier [lookup experiment](../lookup/README.md) measured normal **angles at endpoints** on other inputs. A better estimate of a normal at one time need not better reproduce a difference of normal changes. The change in inputs and metric here prevents attributing the result to either alone.

## How much does the score matter?

Let S be mean squared drift and E be mean squared error in that drift relative to the analytic target at the supplied inputs. We minimize (1−λ) S + λ E for each channel separately. A weight of zero rewards invariance. At one, the question is entirely about fidelity to the supplied inputs. No weight was fitted.

| Channel and shifts | First minimum | First switch | Next minimum | Second switch | Last minimum |
|---|---|---:|---|---:|---|
| Roughness, all | Base and fixed | 0.493626 | Network | 0.947129 | Table |
| Roughness, one | Base and fixed | 0.494077 | Network | 0.953441 | Table |
| Normal, all | Base | 0.398564 | Fixed | 0.486565 | Network |
| Normal, one | Base | 0.390673 | Fixed | 0.488569 | Network |

Adjacent entries tie at the exact switches. The base and fixed-state roughness scores coincide throughout. For normals, the network has lower S and E than the table in both sets, so the table cannot minimize the score at any weight. In contrast, the table better follows roughness but changes more. Even a modest penalty on change can select the network instead.

The switch values above are rounded for reading. The [report](table.txt) lists the full intervals, with endpoints printed to 14 decimals. The `minimum` rows give the unrounded-score solution. The `within_tol` rows include all scores within 10⁻¹⁴ of that minimum, so intervals can overlap. The left and right fields list all tied candidates at each boundary using that tolerance. For example, on one-code normals the base and fixed model are within tolerance of the minimum from about 0.39059744 to 0.39074767.

## Checks and limits

Run `python penalties/table.py` and `python penalties/test_table.py`. The lookup uses the original training design. Scalar interpolation, the dense calibration basis and the inference implementation agreed at every site and code. Both groupings of quadruples, the adjacent control and the previous results passed at absolute tolerance 10⁻¹⁰. We checked the two affine roughness identities and the constant base normal before using their exact zero drifts. We converted the computed RMS values to fractions before squaring for the weight sweep. This preserves the numerical inputs without rounding them to the printed values.

For each candidate we intersected all inequalities against its rivals. Separately, we checked the winners at every pairwise crossing, tolerance boundary and intervening midpoint. The hand checks include a candidate optimal at only one weight and coincident lines.

The target is synthetic, and its structure informed the lookup design. All cases use one calibration phase and shared coverage. These cases test a renderer given four inputs. They do not demonstrate accuracy against a fixed physical trajectory, generalization to new surfaces, visible improvement or runtime savings.
