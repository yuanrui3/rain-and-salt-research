# Equal frost inputs narrow the uncertainty but leave both rankings possible

**With all traces present the lookup table had lower squared interaction error than the neural material for both normals and roughness.** If one carefully chosen reference trace were lost, admissible values for that trace could reverse either comparison. This remained possible when every exact recurrence of a frost input at that site had to give the same reference value. We know the actual synthetic values. There was no observed reversal or missing export.

A trace here is large. One of the 256 phase and site combinations covers 128 nights with four endpoints each. Losing one trace hides 512 reference outputs at a fixed surface location. The predictions, frost inputs and all other reference traces remain available. We score the signed weather-by-action interaction before squaring, with all 32,768 night and site combinations in the denominator.

## Complete evidence and loss of one trace

All numbers below are squared errors or differences in squared errors **multiplied by one million**. Normal error uses the squared Euclidean norm of the three-component interaction residual. Roughness uses the squared scalar residual. Each range gives the smallest and largest possible neural minus table difference with at most one missing trace. The endpoints can involve different sites and different completions.

| Step | Channel | Neural | Table | Difference | Independent cells | Equal inputs linked |
|---|---|---:|---:|---:|---:|---:|
| 2 s | Normal | 1.9091 | 1.5420 | +0.3671 | −133.939 to +127.678 | −128.504 to +122.238 |
| 2 s | Roughness | 1.7419 | 0.0148 | +1.7271 | −70.410 to +67.567 | −68.881 to +66.673 |
| 10 s | Normal | 1.9271 | 1.5586 | +0.3684 | −133.634 to +127.398 | −127.357 to +121.116 |
| 10 s | Roughness | 1.7639 | 0.0149 | +1.7491 | −70.428 to +68.684 | −68.774 to +67.677 |

At two seconds the four phases had 408, 408, 416 and 410 distinct frost values in 512 occurrences each. The most common value in each occurred 105, 105, 97 and 103 times respectively. At ten seconds the corresponding counts were 403, 405, 411 and 408 distinct values with maximum multiplicities 110, 108, 102 and 105. All eight comparisons admitted a strict reversal at one trace. No threshold crossing was a numerical tie. The [full output](traces.txt) includes the all-missing endpoints.

## What the uncertainty means

The [design](TracePlan.md) constrains a missing normal to the upper unit hemisphere and roughness to [0,1]. In the second calculation, equal frost values at a given site must also agree across histories and nights. This still permits very different outputs at arbitrarily close but unequal inputs. An evaluator with the reference equation or credible bounds on its variation could rule out many such completions. The range is a sensitivity bound under limited information. It gives neither the probability of reversal nor the effect of a single lost pixel.

The interaction of each model is fixed. Subtracting the table error from the neural error cancels the squared reference term. We [combine coefficients](Hidden.md) before optimizing each shared reference. The analysis checks every trace for containment, constructs feasible extremizers and directly rescores both methods at those assignments. An independent recurrence checks the optimum at every trace budget. Two constructed 256-trace examples give first ties at 32 losses without linking, while equality across all cells in each example prevents a tie.

These are the existing 512 synthetic training nights with replay states at both step sizes. No held-out score, new lighting comparison, image-quality judgement or forecast result follows. The ten-second run reuses the same nights.

Run `python observability/test_trace.py`, `python observability/test_trace_sensitivity.py` and `python observability/trace_sensitivity.py` from the repository root with the original dependencies. The [implementation](trace_sensitivity.py) verifies signed interactions, direct branch errors, unit normals, repeated reference equality, channel bounds, attainable extrema and strict decisions within the declared absolute tolerance of 10⁻¹².
