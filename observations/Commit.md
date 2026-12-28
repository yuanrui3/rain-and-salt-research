# Earlier corrections increased error even with the same eight physical steps

[Design](CommitPlan.md) · [Scores](commit.txt) · [Calculation](commit.py) · [Independent checks](test_commit.py)

**Keeping the learned correction at every step gave ten times the mean ice thickness response error of keeping it only at the last step.** The all-physical path did better than either. These results concern the order of two weather events in 56 synthetic training pairs. They do not estimate performance on new storms.

The [one versus eight call comparison](README.md) changed the physical integration grid as well as the number of learned corrections. For instance, a 64-minute call with a one-hour step limit takes 60 and then 4 minutes. Eight equal calls take 8 minutes each. We now keep that second grid fixed. For a 128-minute interval all paths use eight steps of 16 minutes.

## Which result does the next step inherit?

Start each weather order at its own ten-second replay state just before the common interval. At every step compute the physical proposal and the [learned proposal](../transition/rollout.py) from the same incoming state. The latter adds a fitted residual to the physical proposal and applies the original constraints. Keep one proposal as the next state. Either choice advances time. There are no intermediate observations. Each schedule makes identical choices for every pair and both weather orders.

| Learned results kept | Thickness error (mm) | Roughness error | Normal error |
|---|---:|---:|---:|
| None | 0.000434 | 0.000331 | 0.000066 |
| Last only | 0.003645 | 0.000434 | 0.000075 |
| First seven only | 0.032573 | 0.001965 | 0.000270 |
| All eight | 0.036862 | 0.002213 | 0.000305 |

We subtract the dry-first result from the wet-first result before measuring error against a common ten-second reference. Scalars use absolute error. Normals use the Euclidean distance between vector differences. The fixed neural material uses predicted eight-bit frost with reference coverage. The analytic target uses reference frost and coverage. All 16 sites enter each score, including closed sites. The [material calibration](../materials/README.md) uses synthetic supervision. This experiment cannot establish visible realism.

## Does the average describe each storm?

Keeping all eight corrections instead of just the last increased thickness response error in 43 pairs, decreased it in three and tied in ten. The mean increase was 0.036154 mm in the 32 shorter pairs and 0.029302 mm in the 24 longer pairs. Both increases survived rescoring against a two-second replay. Roughness error rose in 31 pairs and fell in two. Normal error rose in 32 and fell in one.

The cost of the first seven corrections depends on the last. Without the final correction they added 0.032139 mm on average. With it they added 0.033217 mm. The difference between those effects was positive for the 64-minute group and negative for the 128-minute group. The final correction itself increased mean error for **all 128 choices of the first seven** in both duration groups, across both thickness references and both shading measures. Those choices repeatedly score the same storms.

This isolates a difference between two ways of retaining predictions at the same times. Earlier corrections change the state that later calls receive. The comparison does not separate feedback from residual magnitude or clipping. The [separate timing study](../penalties/Plan.md) fits a terminal correction with a different loss. Its findings cannot be attributed to this repeated update.

## Reading the scores

The four control columns correspond to masks 0, 128, 127 and 255. Bit zero selects the first learned result. The next two columns give the effect of the first seven corrections with the last off and on. Interaction subtracts the former effect from the latter. Lower, tie and higher count storm pairs for all eight versus last only. The final five columns describe enabling the last correction across schedules, with counts and extrema of the change in mean error. Ties use an absolute band of 10⁻⁹.

[Do earlier corrections behave like the last one?](CommitEdges.md)
