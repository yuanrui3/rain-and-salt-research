# When a steadier ice prediction yields less stable shading

*An exploratory study of weather history, numerical update timing and a fixed neural material*

## Abstract

A numerical update can change how much of a weather history survives a time skip. We start each of two histories from its own reference state and move one update during a common weather interval. Across 164 previously inspected synthetic storm pairs, increasing a training penalty reduced the root mean square change in the thickness contrast by 7.9%. Its error against a common reference rose slightly. The uncorrected solver had smaller thickness contrast error than every fitted correction. With eight-bit frost, drift in the roughness and normal contrasts grew by 16.5% and 18.1%. Only 12 pairs showed all three directions together. Reassigning folds preserved the thickness drift reduction in all 32 comparisons but reversed both shading results in 14. We show how the choice of material alone can reverse the ranking on the full sample. The evidence supports checking stability at the material output and measuring accuracy separately. Perceptual visibility remains unknown.

## 1. Which effect should survive a time skip?

Consider a pond after two spells of weather. One history has a wet spell followed by a dry spell. The other experiences the same spells in reverse. Both histories now experience the same weather. A player who pauses midway and a player who skips ahead should see the same consequence of that earlier difference. Moving the simulation update should introduce no new physical event.

Surface processes can store water and deposits in [spatial maps](https://graphics.cs.yale.edu/sites/default/files/dorsey_flow.pdf) and derive [shading detail from material amounts](https://www2.in.tu-clausthal.de/~cgstore/publications/old/MaterialAging.pdf).

[Deep-OSG, equation 14](https://arxiv.org/pdf/2302.03358#page=8) compares a direct prediction from one initial state with two compositions that exchange the step lengths. We use those two orders to ask a different question. How much does moving the update change the difference between two histories? If both endpoints shift by the same amount, our contrast stays fixed even when both endpoints are wrong. We therefore score endpoint accuracy separately. The fitted model corrects the final state after two physical steps. We do not train it to compose with itself. For equally weighted squared discrepancies in the same coordinates, the [RMS contrast drift bound](../scope/Composition.md) is four times the RMS discrepancy from direct predictions.

Let Cₛ be the wet-first value minus the dry-first value under schedule s. Let C★ be that difference from a common reference. We report

    drift = RMS(C_late − C_early)
    error = [mean ‖C_early − C★‖ + mean ‖C_late − C★‖] / 2.

Drift uses a root mean square. Error averages absolute distances for scalars and Euclidean distances for vectors. Both weight storms equally and average material scores over 16 registered sites, including sites with zero coverage. The reference combines a ten-second physical replay with an analytic material. A model that always returns the same surface has zero drift even when it erases the entire effect.

![Two histories enter a common block. The intermediate update moves while the physical endpoint stays fixed.](../penalties/design.svg)

## 2. Matched schedules and a controlled penalty

We used 164 eligible pairs from 512 synthetic training pairs. Each history starts the common block at its own ten-second reference state. The block lasts 24, 32, 40, 48 or 56 minutes. Each schedule takes two physical steps. The first ends eight minutes after the start or eight minutes before the end. Every duration lies on the original training grid. This isolates preservation of an existing effect. Learning it from the original events remains a separate task.

We assigned whole pairs to four folds within strata defined by duration and whether the wet spell was cold. Each excluded fold was scored once. The model corrects the final heat and rime values using the coarse state at the intermediate update, remaining forcing and coarse endpoint. It shares 96 fixed random nonlinear features across all six fits per fold. A ridge penalty of 0.05 regularizes the linear coefficients. The [design](../penalties/Plan.md) gives the complete feature map, clipping rules and controls.

For each fitted output, write the four errors in wet early, dry early, wet late, dry late order. Project them onto the following rows, each divided by two.

    common level          + + + +
    history               + − + −
    schedule              − − + +
    interaction           − + + −

Twice the last projection equals the signed drift before taking RMS because the reference cancels. We weight the squared projections by (1, 5, 5, 1) or (1, 5, 5, 9). A third fit scales all four lower weights by 5/3 to match the higher total. The penalty operates on heat and rime before clipping. Any improvement in thickness or shading must be measured downstream.

## 3. Stability and accuracy diverge

| Predictor | Thickness drift (mm) | Thickness error (mm) | Roughness drift | Normal drift |
|---|---:|---:|---:|---:|
| Lower weight | 0.00127917 | 0.00163026 | 0.00066049 | 0.00010193 |
| Higher weight | 0.00117838 | 0.00163155 | 0.00076980 | 0.00012034 |
| Scaled lower | 0.00130163 | 0.00163189 | 0.00069781 | 0.00010608 |
| Coarse solver | 0.00041013 | 0.00032035 | 0.00000000 | 0.00000000 |

The percentages in the abstract use the lower weight as the baseline and the [higher-precision scores](../penalties/stages.txt). The roughness increase is 16.54974%, which rounds directly to 16.5%.

All columns concern the signed effect of weather order. The last two use eight-bit frost. Roughness is dimensionless. Normal drift uses Euclidean distance in unit-vector coordinates, with no conversion to degrees. The coarse solver had smaller thickness contrast error than every learned correction. Its frost code stayed fixed across schedules on every branch. Its roughness error was still 0.00030610. The design required simultaneous improvements in thickness drift and response accuracy, with no losses on the specified endpoint, shading drift or ice detection checks. The higher weight failed the [joint decision rule](../penalties/README.md) against all three controls. Switching to a two-second reference preserved the direction of the thickness error comparison between weights.

Roughness illustrates why accuracy needs its own column in an evaluation. Although roughness drift rose, mean roughness error fell from 0.00042919 to 0.00041382. Normal error rose from 0.00008774 to 0.00008824. Both comparisons use the same analytic target. A [check using squared errors](../material-modes/Alignment.md#does-cancellation-also-explain-the-weather-experiment) gives the same accuracy rankings. Thickness errors cancelled more strongly across schedules at the higher weight, while roughness errors cancelled less.

How often the simulation updates early also matters for accuracy. In a [retrospective reweighting](Schedules.md), we kept each fitted prediction fixed and used the same early-update probability for every storm and method. With equal schedule weights, the higher penalty beat the lower one on one of four response errors. At 93% early updates it won all four, counting thickness against two reference resolutions, roughness and normal error. The uncorrected solver still beat the higher penalty on every response at every mixture. Reweighting changes the expected error without changing the drift between the two schedules.

Could a better choice of timing rescue the fitted thickness predictions? Even choosing the better schedule for each fit on each pair and the worse one for the coarse solver leaves the coarse solver ahead on average. For the ten-second reference, the [drift bounds](Schedules.md#can-choosing-the-schedule-rescue-a-fitted-correction) put mean thickness contrast error at most 0.000526 mm for the coarse solver and at least 0.000795 mm for every fixed fit. This ordering also holds with the two-second reference. The same argument leaves the shading comparisons unresolved.

### Where does the discrepancy begin?

Continuous frost is 0.85 times rime fraction times a smoothstep of thickness divided by 1.6 mm. The material uses either that value or its nearest eight-bit representation, with reference coverage fixed for each history. The same fitted network supplies local corrections for roughness and the tangent-space normal. This isolates the response at fixed sites while excluding prediction of coverage itself.

In absolute terms the 7.9% reduction in thickness contrast drift was **0.101 µm**, from 1.279 µm to 1.178 µm. That difference between two RMS values gives no threshold for seeing a change.

A [constructed example](test_frost_scale.py) isolates rounding. Center two thicknesses at one third and two thirds of 1.6 mm. Move both from 0.05 µm below their centers to 0.05 µm above. This shared 0.10 µm shift preserves their thickness difference. Smoothstep has equal slopes at mirrored points, so the continuous frost difference also stays fixed when both rime fractions equal 18/289. On the byte scale the centers map to 3.5 and 10. The first code jumps from 3 to 4 while the second stays at 10. Doubling rime to 36/289 removes the jump. This example concerns the material input before masking. It gives no frequency for actual storms or evidence of a visible image change.

Coverage was positive for both histories in 84 pairs, for one in 17 and for neither in 63. A closed gate returns the same base material. Those 63 pairs contribute zero to shading drift by construction. We retain them in the denominator because the design measures the whole sample. The eight-bit frost code changed between schedules on 57 of 328 branches at the lower weight and 67 at the higher weight.

The first warning appears [before neural shading](../penalties/Stages.md). Rime drift rose from 0.006281 to 0.006299. Continuous frost drift rose from 0.000723 to 0.000729. With continuous frost the roughness and normal increases were 3.1% and 3.3%. Rounding amplified the pooled discrepancy in this comparison. Removing pair 30 from scoring reversed both continuous shading increases.

### How typical is the pooled result?

With an absolute tie tolerance of 10⁻⁹, thickness drift fell in 67 pairs, tied in 53 and rose in 44. Among the 67 decreases, both shading drifts tied in 47 with eight-bit frost. With continuous frost both shading drifts fell in 28 and rose in 26. A few large changes can dominate a squared average.

[Omitting one pair from scoring](../penalties/Concentration.md) preserved the pooled eight-bit directions every time. [Refitting after deletion](../deletion/Results.md) reversed at least one shading comparison in 38 of 164 cases. Under [32 reassignments of folds](../fold-choice/Results.md), both byte-based shading drifts rose in 18 and fell in 14. These comparisons repeatedly use the same storms. Their counts measure sensitivity to training composition and cannot estimate population frequencies.

## 4. A material can reverse the ranking

Even one scalar input suffices. Suppose the dry and wet states x and y shift by the same amount b when the update moves. Physical drift is zero. For a shared material f the signed output drift becomes

    f(y+b) − f(y) − f(x+b) + f(x).

For f(z) = z² this is 2b(y−x). More generally, only affine continuous maps on a convex domain preserve zero drift for every such quadruple. Set y halfway between x and x+2b. Zero output drift requires f(y) to equal the mean of the endpoint values. Repeated bisection and continuity give affinity on every segment. The converse follows by substitution. This [identity](../penalties/Curvature.md) assumes one common map. Branch-specific coverage and a second state variable provide additional ways for the shading comparison to change.

Can the reversal survive averaging over all 164 pairs? Keep the continuous frost predictions z and reference masks m fixed. Replace the neural roughness law by

    0.09 + m [0.18z + 0.48 max(z−t, 0)].

Both slopes are positive on covered sites. Changing only the bend t gave the following [witnesses](../spill/HingeResults.md). Values are RMS roughness drift multiplied by a million.

| Bend | Lower weight | Higher weight |
|---:|---:|---:|
| 0.401469 | 422.40 | 483.20 |
| 0.501761 | 229.99 | 161.98 |

We selected these bends using the inspected inputs to challenge a universal ranking. They carry no physical calibration. The exercise demonstrates that even monotonicity and bounded slopes leave the ranking undetermined.

Can a more accurate material also miss the change? In a [separate comparison](../material-modes/Results.md), we held the frost inputs fixed across materials and used squared Euclidean error against an analytic target. Across 6,906,894 combinations of frost codes, the fitted table reduced mean squared error in individual normals by 17.5% relative to the network. It reduced error in the contrast between histories by 25.4%, yet increased error in the change of that contrast across schedules by 21.5%. The network’s errors [cancelled more strongly](../material-modes/Alignment.md) when we subtracted contrasts. The table won all three roughness comparisons. These percentages describe the code grid. They cannot estimate how often players would see a difference.

## 5. Implications and limits

For a time skip, test the signed change between histories under each schedule, compare it to a shared reference and repeat the test after the actual material conversion. Keep the uncorrected solver in the comparison. In this experiment it was the strongest of those four options on thickness accuracy.

What if the saved state already contains error? In a [separate solver test](../inheritance/Results.md) on the same pairs, mean thickness contrast error was 14.751 µm with steps capped at one hour throughout. Using ten-second steps only before the skip reduced it to 0.320 µm. Using them only during the skip gave 14.798 µm. The [ranking of the earlier repair](../inheritance/Omissions.md) survives removal of any 20 pairs. All three paths gave zero schedule drift in the roughness and normal contrasts despite different errors against a shared neural decoder with reference coverage. This test isolates the input state. The main comparison uses an analytic material target.

A changing set of sites can reverse an error trend. In a [separate synthetic experiment](../contact/CohortResults.md), we compared a surface with a stamp against one without it. Between 8 and 10 seconds, the number of sites wet on both surfaces fell from 119 to 56. In seven of ten comparisons across five methods and two material channels, mean error in the stamp’s effect rose on the shrinking set but fell when we tracked either fixed set. All ten comparisons share one replay. On the [63 sites that left the jointly wet set](../contact/CohortExit.md), both mean errors rose slightly for the neural material and fell for the fitted table. In the pond study, [reference coverage stays fixed](../penalties/stages.py) across schedules for each history, ruling out this change in membership.

In a [separate check of missing observations](Readings.md), 24 of 164 pairs kept seven sites and the rest kept six. For normals with continuous frost, changing only the weights reversed the comparison. Higher interaction weight gave higher drift when we weighted pairs equally and lower drift when we weighted readings equally. We chose this example after inspecting the errors.

Coverage also enters the shading calculation. In a [second pond analysis](../coverage/Results.md), we kept every site in the score and let each prediction supply its own ice coverage from thickness. Moving the update changed coverage in 27 of 328 histories at the lower weight and 32 at the higher weight. Raising the weight increased neural roughness drift by 16.34% and normal drift by 17.84%. Mean error in the roughness contrast fell while error in the normal contrast rose. Both endpoint errors rose.

How much does this affect reflected light? With reference coverage and eight-bit frost, [diffuse drift](../normal-geometry/LampResults.md) rose from 58.53 to 69.08 millionths of a unit lamp response. We averaged squared changes over the upper hemisphere before taking the square root. A [single shared lamp](../normal-geometry/FixedResults.md) anywhere within 45° of vertical gave the same ranking after pooling the 164 pairs.

With continuous frost and pair 30 omitted from scoring without refitting, hemisphere drift fell from 30.13 to 29.95 millionths. An overhead lamp gave the opposite ranking. Directions giving an increase occupied only [1.71% of the solid angle](../normal-geometry/CapArea.md) within that 45° cap. Restoring just 0.10% of the total weight to that pair reversed the hemisphere ranking again, even while two high lamps still disagreed. This describes a selected sensitivity case. It gives no estimate of how often the effect occurs outdoors.

The data were synthetic and previously inspected. Cross-fitting keeps a pair out of its own fit but cannot undo prior inspection. We measured material parameters at known coordinates. Visibility under realistic lighting, filtering and motion still requires an image or observer study.

[Complete scores](../penalties/weather.txt) · [Reproduction entry point](../reproduce.py) · [Extended paper](../PAPER.md)
