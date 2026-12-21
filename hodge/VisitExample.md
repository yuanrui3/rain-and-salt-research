# A mark after the source has cleared

This constructed example isolates one mechanism in the [recording test](VisitPlan.md). It needs two coordinates in one block, no fitted material and no ambiguous rounding. It does not use the stamp replay.

The predictor stores an approximation to a two-component angular field. For each block, the residual writer divides its largest absolute coefficient by seven to obtain the quantization step. A large change at one site can therefore change the precision available at another.

## Two sites and four observations

Use the first two components of the outgoing east border block. They are horizontal chart coordinates on distinct sites of the last row. All other coordinates and the entire comparison branch stay zero. A value x denotes the unit normal (−sin x, 0, cos x). Set h = 1/16 radian, a = 7h and b = 3h/8. Both a and b are exactly representable in the stored peak format. Start at zero and commit each record.

| Observation | Early input | Late input | Early reconstruction | Late reconstruction |
|---|---|---|---|---|
| First | (0, 0) | (0, 0) | (0, 0) | (0, 0) |
| Second | (a, 0) | (−a, 0) | (a, 0) | (−a, 0) |
| Third | (a, b) | (a, b) | (a, b) | (a, 0) |
| Fourth | (0, 0) | (0, 0) | (0, b) | (0, 0) |

At the third observation the Early residual is (0, b). It retains b exactly. The Late residual is (2a, b), so its step is 2h and b rounds to zero. At the fourth observation the Early residual is (−a, −b). With step h the small negative correction rounds to zero, leaving b behind. The Late residual is (−a, 0) and clears exactly.

The algebra works throughout 0 &lt; b &lt; h/2 in exact arithmetic, with 0 &lt; 7h &lt; π/2. The peak is recomputed at every step. For this example the RMS distance between the two decoded responses is **2 sin(b/2) / √221** at both shared observations after the schedules diverge. Only one normal differs. Its Euclidean distance is the chord length for angle b. At the third observation Early is accurate. At the fourth Late is accurate. The same gap alone cannot tell us which is right.

## Controls

Preview and Independent both lose b at the third observation on either schedule. Both return to zero at the fourth. Clear retains the third-observation gap and removes the final one. This example gives no frequency estimate. The exact source here is a deliberately sparse border field. It is not a model of wetness or a claim about the magnitude of a visible artifact.

Run `python hodge/test_visit_example.py` to check the stored peaks and signed digits, the independent spatial writer, both decoders, all four rules, and the chord calculation at nine interior parameter choices. The [schedule bounds](VisitIdentity.md) cover more general changes.
