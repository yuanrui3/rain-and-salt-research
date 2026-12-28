# When a steadier ice prediction yields less stable shading

*An exploratory study of weather history, numerical update timing and a fixed neural material*

## Abstract

A numerical update can change how much of a weather history survives a time skip. We start each of two histories from its own reference state and move one update during a common weather interval. Across 164 previously inspected synthetic storm pairs, increasing a training penalty reduced the root mean square change in the thickness contrast by 7.9%. Its error against a common reference rose slightly. That increase was sensitive to the fit. Across 16 further feature draws and four fold assignments, the same penalty change reduced error in 60 of 64 combinations. The uncorrected solver had smaller thickness contrast error than every fitted correction. With eight-bit frost, drift in the roughness and normal contrasts grew by 16.5% and 18.1%. Only 12 pairs showed all three directions together. Reassigning folds preserved the thickness drift reduction in all 32 comparisons but reversed both shading results in 14. We show how the choice of material alone can reverse the ranking on the full sample. The evidence supports checking stability at the material output and measuring accuracy separately. Perceptual visibility remains unknown.

## 1. Which effect should survive a time skip?

Consider a pond after two spells of weather. One history has a wet spell followed by a dry spell. The other experiences the same spells in reverse. Both histories now experience the same weather. A player who pauses midway and a player who skips ahead should see the same consequence of that earlier difference. Moving the simulation update should introduce no new physical event.

Surface processes can store water and deposits in [spatial maps](https://graphics.cs.yale.edu/sites/default/files/dorsey_flow.pdf) and derive [shading detail from material amounts](https://www2.in.tu-clausthal.de/~cgstore/publications/old/MaterialAging.pdf).

[Deep-OSG, equation 14](https://arxiv.org/pdf/2302.03358#page=8) compares a direct prediction from one initial state with two compositions that exchange the step lengths. We use those two orders to ask a different question. How much does moving the update change the difference between two histories? If both endpoints shift by the same amount, our contrast stays fixed even when both endpoints are wrong. We therefore score endpoint accuracy separately. The fitted model corrects the final state after two physical steps. We do not train it to compose with itself. For equally weighted squared discrepancies in the same coordinates, the [RMS contrast drift bound](../scope/Composition.md) is four times the RMS discrepancy from direct predictions.

Let Cₛ be the wet-first value minus the dry-first value under schedule s. Let C★ be that difference from a common reference. We report

    drift = RMS(C_late − C_early)
    error = [mean ‖C_early − C★‖ + mean ‖C_late − C★‖] / 2.

Drift uses a root mean square. Error averages absolute distances for scalars and Euclidean distances for vectors. Both weight storms equally and average material scores over 16 registered sites, including sites with zero coverage. For each material contrast we pair the same surface coordinate across the two histories and both update schedules before averaging over sites. The reference combines a ten-second physical replay with an analytic material. A model that always returns the same surface has zero drift even when it erases the entire effect.

![Two histories enter a common block. The intermediate update moves while the physical endpoint stays fixed.](../penalties/design.svg)

## 2. Matched schedules and a controlled penalty

We used 164 eligible pairs from 512 synthetic training pairs. Each history starts the common block at its own ten-second reference state. The block lasts 24, 32, 40, 48 or 56 minutes. Each schedule takes two physical steps. The first ends eight minutes after the start or eight minutes before the end. Every duration lies on the original training grid. This isolates preservation of an existing effect. Learning it from the original events remains a separate task.

We assigned whole pairs to four folds within strata defined by duration and whether the wet spell was cold. Each excluded fold was scored once. The model corrects the final heat and rime values using the coarse state at the intermediate update, remaining forcing and coarse endpoint. It shares 96 fixed random nonlinear features across all six fits per fold. A ridge penalty of 0.05 regularizes the linear coefficients. The [design](../penalties/Plan.md) gives the complete feature map, clipping rules and controls.

For each fitted output, write the four errors in wet early, dry early, wet late, dry late order. Project them onto the following rows, each divided by two.

    common level          + + + +
    history               + − + −
    schedule              − − + +
    interaction           − + + −

Twice the last projection equals the signed drift before taking RMS because the reference cancels. The [score table](../penalties/weather.txt) uses a different normalization. Its column I reports the RMS of the interaction coefficient formed by dividing the signed sum by four. Reported drift is four times that column. We weight the squared projections by (1, 5, 5, 1) or (1, 5, 5, 9). A third fit scales all four lower weights by 5/3 to match the higher total. The penalty operates on heat and rime before clipping. Any improvement in thickness or shading must be measured downstream.

## 3. Stability and accuracy diverge

| Predictor | Thickness drift (mm) | Thickness error (mm) | Roughness drift | Normal drift |
|---|---:|---:|---:|---:|
| Lower weight | 0.00127917 | 0.00163026 | 0.00066049 | 0.00010193 |
| Higher weight | 0.00117838 | 0.00163155 | 0.00076980 | 0.00012034 |
| Scaled lower | 0.00130163 | 0.00163189 | 0.00069781 | 0.00010608 |
| Coarse solver | 0.00041013 | 0.00032035 | 0.00000000 | 0.00000000 |

The percentages in the abstract use the lower weight as the baseline and the [higher-precision scores](../penalties/stages.txt). The roughness increase is 16.54974%, which rounds directly to 16.5%. The [eight-place table](ReaderPrecision.md) fixes the direction but leaves the last percentage digit ambiguous. The roughness scores to nine places are 0.000660494 and 0.000769804.

All columns concern the signed effect of weather order. The last two use eight-bit frost. Roughness is dimensionless. Normal drift uses Euclidean distance in unit-vector coordinates, with no conversion to degrees. The coarse solver had smaller thickness contrast error than every learned correction. Its frost code stayed fixed across schedules on every branch. Its roughness error was still 0.00030610. The design required simultaneous improvements in thickness drift and response accuracy, with no losses on the specified endpoint, shading drift or ice detection checks. The higher weight failed the [joint decision rule](../penalties/README.md) against all three controls. Switching to a two-second reference preserved the direction of the thickness error comparison between weights.

### Which quantity improved?

The higher penalty moved the three measures of roughness in different directions. Individual predictions became less accurate, yet subtracting the two histories canceled enough error to improve the weather contrast. That contrast also became more sensitive to update timing. Both the endpoint increase and contrast decrease occurred together in [10 of 164 pairs](../penalties/PatchCancellation.md). Those ten contributed a decrease of 52.12 millionths to the mean contrast error. The remaining pairs contributed an increase of 36.75 millionths.

| Change from lower to higher penalty | Contrast drift | Contrast error | Endpoint error |
|---|---:|---:|---:|
| Ice thickness | −7.88% | +0.08% | −1.09% |
| Roughness | +16.55% | −3.58% | +6.25% |
| Surface normal | +18.06% | +0.57% | +1.85% |

Negative values indicate a decrease in the measured quantity. Drift is the RMS change in contrast across schedules. Errors average absolute distances from the reference, using Euclidean distance for normals. Endpoint error scores the two histories separately. Each percentage uses the corresponding [lower-penalty score](../penalties/weather.txt) as its denominator.

Mean roughness contrast error fell from 0.00042919 to 0.00041382. Normal contrast error rose from 0.00008774 to 0.00008824. Both comparisons use the same analytic target. A [check using squared errors](../material-modes/Alignment.md#does-cancellation-also-explain-the-weather-experiment) gives the same accuracy rankings. Thickness errors cancelled more strongly across schedules at the higher weight, while roughness errors cancelled less.

How often the simulation updates early also matters for accuracy. In a [retrospective reweighting](Schedules.md), we kept each fitted prediction fixed and used the same early-update probability for every storm and method. With equal schedule weights, the higher penalty beat the lower one on one of four response errors. At 93% early updates it won all four, counting thickness against two reference resolutions, roughness and normal error. The uncorrected solver still beat the higher penalty on every response at every mixture. Reweighting changes the expected error without changing the drift between the two schedules.

Could a better choice of timing rescue the fitted thickness predictions? Even choosing the better schedule for each fit on each pair and the worse one for the coarse solver leaves the coarse solver ahead on average. For the ten-second reference, the [drift bounds](Schedules.md#can-choosing-the-schedule-rescue-a-fitted-correction) put mean thickness contrast error at most 0.000526 mm for the coarse solver and at least 0.000795 mm for every fixed fit. This ordering also holds with the two-second reference. A [direct check](ScheduleOracle.md) went further. Even choosing both the correction and its update time separately on every storm pair left mean thickness contrast error 0.00057362 mm above the solver’s against the ten-second reference.

For shading, the answer depends on what the timing rule knows. With the reference errors in hand, [four of six corrections](ScheduleJoint.md) beat the coarse solver on both roughness and normal contrast error using a single timing choice per pair. None did so under any of the 1,024 policies based on duration and wet-spell temperature class alone. The first comparison gives a hindsight bound. It does not show that an online policy can find those choices.

For the higher interaction weight, [any single timing swap](ScheduleFault.md) preserved both shading gains. Two chosen swaps could defeat every deterministic policy, with the choice of swaps allowed to depend on the policy. For the endpoint correction, [17 of the 2⁴⁴](ScheduleFaultEdge.md) timing patterns on the 44 pairs affecting the comparison survived every single swap. These counts concern worst cases on the same records.

[Choosing timing without the target](ScheduleProxy.md) gave a different result. For each weather history we chose the time that minimized the predicted frost byte difference between the correction and the solver, breaking ties early. At least 255 of 328 histories tied for every fit. All six corrections lost on both shading errors with reference or predicted coverage. This test also let histories choose different schedules, so it changes two assumptions at once.

[Sharing one timing choice per storm pair](ScheduleAlias.md) still failed for all six fits when we minimized the summed byte discrepancy. Even hindsight failed with only the two sums. With all input bytes, four fits could improve both shading errors in hindsight, but every timing-sensitive pair had a unique input within its fit. Requiring a common default for inputs absent from other folds erased all joint gains.

[At most two of the four corrections can win together](ScheduleCrossTriple.md) if every method must use the same timing for each storm pair. The history, schedule and both fits admit a win for each pair of fits, yet their average normal error exceeds the coarse solver’s even with the best shared timing for that average. These small synthetic differences show why the timing rule belongs in the evaluation protocol. [Removing a single storm pair](ScheduleBranch.md) permitted a common win for those three fits in 20 of 164 cases. The other 144 still excluded it. Predictions stayed fixed.

### Where does the discrepancy begin?

Continuous frost is 0.85 times rime fraction times a smoothstep of thickness divided by 1.6 mm. The material uses either that value or its nearest eight-bit representation, with reference coverage fixed for each history. The same fitted network supplies local corrections for roughness and the tangent-space normal. This isolates the response at fixed sites while excluding prediction of coverage itself.

In absolute terms the 7.9% reduction in thickness contrast drift was **0.101 µm**, from 1.279 µm to 1.178 µm. That difference between two RMS values gives no threshold for seeing a change.

A [constructed example](test_frost_scale.py) isolates rounding. Center two thicknesses at one third and two thirds of 1.6 mm. Move both from 0.05 µm below their centers to 0.05 µm above. This shared 0.10 µm shift preserves their thickness difference. Smoothstep has equal slopes at mirrored points, so the continuous frost difference also stays fixed when both rime fractions equal 18/289. On the byte scale the centers map to 3.5 and 10. The first code jumps from 3 to 4 while the second stays at 10. Doubling rime to 36/289 removes the jump. This example concerns the material input before masking. It gives no frequency for actual storms or evidence of a visible image change.

Coverage was positive for both histories in 84 pairs, for one in 17 and for neither in 63. A closed gate returns the same base material. Those 63 pairs contribute zero to shading drift by construction. We retain them in the denominator because the design measures the whole sample. The eight-bit frost code changed between schedules on 57 of 328 branches at the lower weight and 67 at the higher weight.

The first warning appears [before neural shading](../penalties/Stages.md). Rime drift rose from 0.006281 to 0.006299. Continuous frost drift rose from 0.000723 to 0.000729. With continuous frost the roughness and normal increases were 3.1% and 3.3%. Rounding amplified the pooled discrepancy in this comparison. Removing pair 30 from scoring reversed both continuous shading increases.

### How typical is the pooled result?

With an absolute tie tolerance of 10⁻⁹, thickness drift fell in 67 pairs, tied in 53 and rose in 44. Among the 67 decreases, both shading drifts tied in 47 with eight-bit frost. With continuous frost both shading drifts fell in 28 and rose in 26. A few large changes can dominate a squared average.

Did the same storms also have larger errors? Among the 67 steadier pairs, the [thickness contrast error](../penalties/StormInterval.md) fell on 36 and rose on 31. Of the 36 that improved on both measures, [nine had higher drift in both material channels](../penalties/JointAccuracy.md) with eight-bit frost. Within those nine, [both material errors increased on five](../penalties/AccuracyTransfer.md), decreased on three and moved in opposite directions on one. We compared the same registered sites to an analytic target. The five examples establish that stability and accuracy can both improve in thickness while both worsen downstream. The [same five pairs](../penalties/Membership.md) qualified with neural and analytic shading, each under reference and predicted coverage. When we removed frost rounding from both predictions and targets, [two of those five remained and two other pairs joined them](../penalties/EncodingMembership.md) across all four conditions.

The five eight-bit examples give equal weight to early and late errors. Only [one pair](../penalties/TimingIdentity.md) retained all six directions under every weighting of those errors in all four conditions. On that pair the [uncorrected solver](../penalties/SolverTiming.md) had lower thickness drift and smaller thickness contrast errors at both schedules than either fitted correction. Both corrections still gave smaller normal contrast errors at the early update. With [continuous frost on both sides](../penalties/TimingPrecision.md), no storm retained all six directions under every weighting across all four conditions.

### Does the ranking depend on which storms count most?

Keep the fits fixed and ask how the higher interaction weight changes drift. The first two rows agree. In the third, moving 0.483% of total weight between two storms in the same fold reverses both continuous shading results. Every pair still contributes. For scale, one pair originally carries 1/164, about 0.610%.

| Scoring weights | Thickness | Roughness, byte | Normal, byte | Roughness, continuous | Normal, continuous |
|---|---|---|---|---|---|
| Equal per pair | Lower | Higher | Higher | Higher | Higher |
| Equal per fold | Lower | Higher | Higher | Higher | Higher |
| One transfer within a fold | Lower | Higher | Higher | Lower | Lower |

[Equalizing fold totals](../penalties/FoldMass.md) preserves the mix within each fold. [Moving weight inside a fold](../penalties/PairMass.md) changes that mix. We selected the example by [searching 6,590 transfers](../penalties/SharedMass.md). Just 36 could reverse both continuous rankings while preserving the other three directions. The [rounded example](../penalties/MassTolerance.md) clears the reporting tolerance.

Changing training data is a different test. [Omitting one pair from scoring](../penalties/Concentration.md) always preserved both eight-bit directions. [Refitting after deletion](../deletion/Results.md) reversed at least one in 38 of 164 cases. Under [32 fold reassignments](../fold-choice/Results.md), both eight-bit shading drifts rose in 18 and fell in 14. Keeping the original folds and [redrawing the nonlinear features](../fold-choice/FeatureDraw.md), only 6 of 16 draws raised both eight-bit drifts. All 16 reduced thickness drift. Across four assignments of those draws, even [bringing both schedules to their midpoint](../fold-choice/Midpoint.md) would leave each fit with more absolute thickness contrast error than the coarse solver in all 64 combinations. The [same gap remained at the material output](../fold-choice/VectorGap.md) in both roughness and normals. The higher weight improved the original normal midpoint while increasing its full error.

[Midpoint averaging retained at least 91.2% of the error](../fold-choice/Movement.md) in each of the 384 comparisons across the two weights and three channels. Even [choosing the best blend for each storm pair](../fold-choice/Blend.md) with knowledge of the target left thickness error above the coarse baseline throughout. In one of 128 fits, a single unequal blend beat that baseline in both shading channels. Yet [both individual predictions were worse](../fold-choice/BlendEndpoint.md) in both channels. Even [choosing weights separately at each site and endpoint](../fold-choice/EndpointFloor.md) failed to improve all four mean endpoint scores in 123 of the 128 fits. Of the five remaining fits, [three admitted choices](../fold-choice/JointBudget.md) that also improved both contrasts. This calculation uses the target at every site. Requiring a [single weight per storm pair](../fold-choice/StormResolution.md) across both histories, all sites and both channels left just one successful fit. Both coarse schedules produced [identical material outputs](../fold-choice/CoarseBlend.md) at every registered site, despite changes in the underlying thickness. With [predicted coverage](../fold-choice/WitnessCoverage.md), the saved weights still improved all four endpoint scores but lost both contrast improvements. A second search on that fit recovered all six improvements using the reference. These counts describe sensitivity on reused storms.

### Does finer rounding preserve a ranking?

In a [precision sweep](../penalties/FrostDepth.md) we held the neural material and reference coverage fixed. For each storm pair we classified the effect of increasing the interaction weight on each shading drift as lower, tied within 10⁻⁹, or higher. Compared with continuous frost, rounding changed at least one label on 84 of 164 pairs at eight bits and nine at sixteen bits. Four pairs that agreed at fifteen bits disagreed at sixteen.

![Measured ranking changes and unresolved comparisons across nine frost precisions](frost_precision.svg)

[Signed intervals and exact cancellations](../penalties/FrostShared.md) settled whether either label changed for every pair at both endpoint precisions. On the seven intermediate grids [24 comparisons remained unresolved](../penalties/FrostTransfer.md) across 20 distinct pairs. Every definite decision matched replay, although one [numerical interval missed zero](../penalties/FrostGapAudit.md) inside the tie band. These retrospective counts measure ranking sensitivity on reused synthetic inputs. They cannot establish a visible difference or a storage target.

## 4. A material can reverse the ranking

Even one scalar input suffices. Suppose the dry and wet states x and y shift by the same amount b when the update moves. Physical drift is zero. For a shared material f the signed output drift becomes

    f(y+b) − f(y) − f(x+b) + f(x).

For f(z) = z² this is 2b(y−x). More generally, only affine continuous maps on a convex domain preserve zero drift for every such quadruple. Set y halfway between x and x+2b. Zero output drift requires f(y) to equal the mean of the endpoint values. Repeated bisection and continuity give affinity on every segment. The converse follows by substitution. This [identity](../penalties/Curvature.md) assumes one common map. Branch-specific coverage and a second state variable provide additional ways for the shading comparison to change.

Preserving zero drift is weaker than preserving a ranking. A linear map that triples the first coordinate changes the lengths of (1, 0) and (0, 2) from 1 and 2 to 3 and 2. With freely varying states in a convex domain and continuous branch maps fixed across schedules, [universal preservation of strict rankings](DriftOrder.md) requires a shared linear part that scales every length equally. The branch offsets may differ. This argument need not apply on the subset of states a weather solver can reach.

To separate the mathematical condition from the fitted storm results, we compared constructed frost inputs at full coverage. Changing one late code sometimes increased input drift from zero to one code while reducing normal drift. This occurred in 51 of 11,772 neural comparisons and none of the analytic comparisons for that change. After [binary16 storage and normalization](DriftOrderStorage.md), 44 of those 51 remained and 11 new cases appeared. These counts describe the chosen grid.

On the [164 inspected storm pairs](DriftOrderPairs.md), storage changed no labels. [Repeated inputs](DriftOrderKeys.md) force 136 ties for any deterministic lookup at fixed sites. Even so, a [single shared scalar table](DriftOrderForm.md) can give either pooled ordering if its entries are free. For a [shared increasing response](DriftOrderSteps.md) blended by the reference gate, we bounded adjacent slopes relative to a linear ramp. The joint arm retains higher pooled drift within 11.96% of the ramp slope. At 11.97% [a reversal is possible](DriftOrderBox.md). This does not imply a reversal for the trained material.

For the trained outputs, [independent rounding choices](DriftOrderRound.md) between adjacent binary16 levels can reverse the pooled squared drift difference for raw normals, while the difference for roughness stays positive. Each repeated key keeps its choice at each site and component. With one [shared threshold](DriftOrderCut.md), both differences stay positive throughout the sweep. The sign ambiguity for raw normals disappears [after exact normalization](DriftOrderUnit.md). Even independent neighboring choices keep the squared drift difference positive at all 16 sites. A [uniform error bound](DriftOrderError.md) extends this result for the pooled score to small errors in the normalized outputs.

[Normalization in binary32](DriftOrderArithmetic.md) preserves the sign even with subsequent half storage. Using half throughout permits a reversal for some tables, although nearest-even and [all common thresholds](DriftOrderHalf.md) preserve the sign. Under a specified law of [independent table draws](DriftOrderTail.md), the reversal probability is bounded above by 2.025 × 10⁻⁴⁵. This bound depends on independence and describes no measured device frequency.

Across the [32 fold reassignments](DriftOrderFolds.md), storing raw half normals changed the normal ranking on assignment 29 alone. The [length error](DriftOrderProjection.md) explained the change. Storing only two half components and [reconstructing positive z in binary32](DriftOrderXY.md) retained all 32 normal rankings. None of these arithmetic choices changed the joint decision.

With [fixed integer coordinates](DriftOrderFixed.md), increasing precision from 8 to 10 bits per coordinate over ±1 reduced maximum vector error but increased the number of changed normal rankings from 13 to 15. Even the finest tested linear grid lost [30 individual drift measurements](DriftOrderLoss.md), all from two storm pairs with [partial coverage](DriftOrderGate.md). A [nonlinear grid](DriftOrderPower.md) at 12 bits per coordinate recovered all 30, but it more than doubled the drift magnitude for 11 occurrences of one storm pair.

[Filtering](DriftOrderFilter.md) made decoding order matter. On 2 × 2 blocks at 16 bits per coordinate, decoding nonlinear codes before averaging kept all 32 reassigned rankings relative to the filtered reference. Averaging the codes first changed three. [Storing a separate pair per block](DriftOrderLevel.md) preserved all 32 when built from decoded base sites but changed one when built from the uncompressed sites.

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

### Where did the error enter?

What if the saved state already contains error? In a [separate solver test](../inheritance/Results.md) on the same pairs, mean thickness contrast error was 14.751 µm with steps capped at one hour throughout. Using ten-second steps only before the skip reduced it to 0.320 µm. Using them only during the skip gave 14.798 µm. The [ranking of the earlier repair](../inheritance/Omissions.md) survives removal of any 20 pairs. All three paths gave zero schedule drift in the roughness and normal contrasts despite different errors against a shared neural decoder with reference coverage. This test isolates the input state. The main comparison uses an analytic material target.

The choice of stage was more stable than the choice of a single weather event. With hourly steps, [replaying individual pairs](../inheritance/RepairSynthesis.md) showed that refining the full prefix still beat refining only the skip or doing neither after any 42 omissions. If we could refine only one event, [one omission](../inheritance/EventInfluence.md) could put preparation ahead of the dry spell. These comparisons hold the predictions fixed.

A [selective update](../inheritance/FrozenSkip.md) used hourly steps when the model kept the surface frozen and half-hour steps otherwise. Compared with a uniform half-hour limit, it preserved thickness within numerical precision but changed shading parameters in 218 of 656 history and schedule combinations. It saved 1,302 active updates and no padded batch updates. A [product of relaxation factors](../inheritance/FrozenProduct.md) saved 1,990 active updates with the same padded count and matched all final materials here within tolerance.

### What can a reading tell us about an action?

[Matching the wrong sites](../contact/Registration.md) can preserve every film depth and both endpoint errors while changing the estimated response to a stamp. On a 221-site grid, moving [44 rows](../contact/LinkageSwap.md) by one centimetre reversed the table and neural normal-error ranking at both distinct states. That same permutation failed to reverse either ranking on three other material phases.

Allowing the mismatch to change for every comparison gave [five of eight](../contact/LinkagePhase.md) possible reversals across four phases and two states. Requiring the two eight-bit neural normal codes to agree before contact ruled out all five. The check still allowed [116 of 221](../contact/LinkageCode.md) sites to move on the original phase. A ranking can survive a faulty join. We recommend checking unique site IDs before subtracting responses.

Could this explain the weather result? We allowed [any fixed permutation](WeatherJoin.md) of the 16 dry-first sites across all 164 pairs, shared by both schedules and methods. The higher penalty still increased drift under every such assignment. The [percentage increase](WeatherJoinRatio.md) ranged from 15.05% to 16.55% for roughness and 6.09% to 18.06% for normals. Correct registration attained both upper bounds.

The answer changed when we allowed [a different permutation per storm](WeatherJoinStorm.md), still shared across schedules and methods. Roughness drift always increased. For normals, [seven targeted swaps](WeatherJoinLinks.md) across four storm pairs changed an 18.06% increase into a 0.48% decrease. These 14 misplaced rows among 2,624 are the minimum needed to reverse the sign. Restricting the mistakes to three pairs [raises the minimum to 16](WeatherJoinClose.md). We used known site IDs in the reported experiment. The swaps measure sensitivity to a constructed error.

A [mismatch confined to the late schedule](WeatherJoinLate.md) breaks cancellation of the reference contrast. Of 19,680 single swaps, 1,171 reversed the normal comparison when scoring predictions alone. None reversed it when scoring residuals. Requiring the coarse control to retain zero drift excluded every late-only reversal, even with multiple swaps. That control misses the seven swaps above because both schedules share them. All [9,000 undetected swaps](WeatherJoinBlind.md) in the late-only test occurred in 75 pairs where zero reference coverage gave all sites identical material outputs.

A changing set of sites can reverse an error trend. In a [separate synthetic experiment](../contact/CohortResults.md), we compared a surface with a stamp against one without it. Between 8 and 10 seconds, the number of sites wet on both surfaces fell from 119 to 56. In seven of ten comparisons across five methods and two material channels, mean error in the stamp’s effect rose on the shrinking set but fell when we tracked either fixed set. All ten comparisons share one replay. On the [63 sites that left the jointly wet set](../contact/CohortExit.md), both mean errors rose slightly for the neural material and fell for the fitted table. In the pond study, [reference coverage stays fixed](../penalties/stages.py) across schedules for each history, ruling out this change in membership.

Even the contrast itself can rise while no retained site increases. In a [synthetic wash and stamp](../footprint/BoundaryCohort.md), mean absolute roughness contrast rose from 0.03918 to 0.04480 between 11 and 12 seconds. Of the 56 sites still covered in both orders, 24 decreased, 32 stayed constant and none increased. Another [17 sites](../footprint/Boundary.md) retained film only when washed first. The reversal in mean roughness contrast persisted under [200 other detail seeds](../footprint/BoundaryPhase.md) on the same film.

The pond comparison rounds frost before shading. In the stamp experiment we kept film continuous and [rounded roughness after shading](../footprint/BoundaryBits.md). At eight bits the two mean directions survived in every phase, yet the answer to “Did any retained site increase?” changed in 127 of 201 phases. Given only the codes and shared site IDs, a [conservative interval test](../footprint/BoundaryBounds.md) certified the reversal in zero phases at eight bits and all phases at eleven.

Under [twelve equally weighted lamps](../footprint/LampCohort.md) the same reversal appeared in reflected intensity for all 201 phases. Only two lamps produced it in every phase on their own. In a [search over paired weight transfers](../footprint/LampCohortShift.md), shifting about 0.18% of the total weight between two lamps sufficed to break the reversal in one phase. A [bound for simultaneous changes](../footprint/LampCohortExact.md) shows that no smaller movement than the first failing transfer can do so on these inputs. The storm experiment below holds coverage fixed across schedules.

Knowing which state produced a reading helps only to the extent that the states predict different consequences. In [three synthetic conflicts](../contact/ActionRisk.md), a predictor saw noisy calibration readings and a target code. In 8 of 48 comparisons, the case with lower identification error had higher minimum squared error for the change in roughness after an action. In one example with independent uniform errors and equal priors, the easier case had 9/16 of the identification error, yet its possible roughness changes were farther apart. The cases used different sites. These repeated comparisons illustrate how the choice of loss affects a ranking. When we [matched the sites](../contact/ActionMatched.md) across materials using independent errors and equal priors, the reversal disappeared. With all calibration readings, one material identified the state perfectly in each comparison. That makes a reversal impossible.

In a [larger matched test](../contact/ActionPositive.md) with two calibration readings and errors up to two codes, 471 of 75,392 assignments gave positive, unequal identification errors. Testing four actions on those assignments gave reversals in 219 of 1,884 comparisons for roughness and 12 of 1,884 for normal changes. These counts measure how well each material’s own response can be predicted. They cannot establish which material looks more realistic. The [mean identification error](../contact/ActionPopulation.md) was higher for the neural material on the 471 assignments but lower when we included all assignments. This held in both phases. Cases where only one material identified the state perfectly changed the ranking.

A [decision after a failed match](../contact/ActionFallback.md) had a large effect in the same synthetic bank. We used analytic readings and asked the neural material to identify the state. In the two phases, neither candidate explained 9.76% and 9.25% of readings, respectively. Changing only those decisions from equal weights to the closer allowed range of readings reduced total identification error from 4.9472% to 0.0874% and from 4.7019% to 0.0951%. These rates depend on the assumed bounded noise. Choosing the closer range instead of the closer center saved about eight mistakes per million decisions under independent noise. Even with every pair of errors independent, [exact bounds](../contact/ActionJoint.md) allow either rule to win.

An [action inside the skip](../contact/Marked.md) can cost little to retain even when moving it to the end changes the result. Consider a depth from 0 to 255 updated by clipped unit shifts. An exact fixed-width record that returns the final depth for any starting byte needs 23 bits. Returning both outcomes with and without a one-unit addition at a marked point needs 25 bits. The reader gets the starting depth but neither the shifts nor the marked time. These counts exclude the shared decoder. Allowing either [unit direction](../contact/MarkedBoth.md) needs 26 bits. Allowing [any signed dose](../contact/MarkedDose.md) at that same boundary needs 39 bits, compared with 45 for jointly encoding independent transfers before and after the action. With [64 choices](../contact/MarkedSequence.md), the final-response record takes 1,053 bits versus 1,457 for independent transfers. It does not preserve intermediate depths. Allowing the reader to [choose any intermediate visit](../contact/MarkedVisits.md) after encoding raises the requirement back to 1,457 bits. The [standalone analysis](SkipRecords.md) extends the counting argument to final material labels.

Sampling limits what we can say about recovery. In [eleven invented contact histories](../contact/ContactRead.md), readings at seconds 2, 5 and 9 identified the final loss decision within that set. When we allowed [other responses](../contact/ContactBiasLoss.md), none of the eleven sparse records determined that decision, even with baseline calibration and no residual noise. A response could return at second 12, leaving too little follow-up to confirm loss.

A [physical rate limit](../contact/ContactRate.md) can also contradict the readings. Using every second of these synthetic records, we allowed the calibration offset to drift by 1 µm/s without a reset. Limiting post-release changes in true contrast to 40 µm/s ruled out 90 of 121 conditions across eleven residual allowances. Of 110 previously ambiguous conditions, only one gained a definite answer, 80 became inconsistent and 29 remained ambiguous. Seven records shared one contrast series. Counting each of the [five distinct series](../contact/ContactRateMultiplicity.md) once left 30 of 55 conditions inconsistent.

### Which sites and coverage values enter the score?

In a [separate check of missing observations](Readings.md), 24 of 164 pairs kept seven sites and the rest kept six. For normals with continuous frost, changing only the weights reversed the comparison. Higher interaction weight gave higher drift when we weighted pairs equally and lower drift when we weighted readings equally. We chose this example after inspecting the errors.

Coverage also enters the shading calculation. In a [second pond analysis](../coverage/Results.md), we kept every site in the score and let each prediction supply its own ice coverage from thickness. Moving the update changed coverage in 27 of 328 histories at the lower weight and 32 at the higher weight. Raising the weight increased neural roughness drift by 16.34% and normal drift by 17.84%. Mean error in the roughness contrast fell while error in the normal contrast rose. Both endpoint errors rose.

A [storage test](../normal-geometry/ReplayGuarantee.md) separated agreement on model ranking from agreement on the size of the difference. We used predicted coverage, binary32 network and site arrays, and a continuous frost target. We let each storm's weight vary by up to 13.4% before normalization. A 13-bit frost replay [reversed both rankings](../normal-geometry/ReplaySource.md) at one such weighting. Refining one selected storm for four extra bytes kept both rankings correct for every such weighting, yet increased the worst discrepancy in the roughness comparison. For each channel we compared the models’ weighted sums of squared drift. We measured how much replay changed the gap, relative to the target gap at equal weights. Reducing the worst discrepancy in each channel while protecting both rankings required at least four storm refinements in this format. Four sufficed, taking the replay from 7,616 to 7,632 bytes. We chose these storms after inspecting the target.

### What reaches the reflected light?

How much does this affect reflected light? With reference coverage and eight-bit frost, [diffuse drift](../normal-geometry/LampResults.md) rose from 58.53 to 69.08 millionths of a unit lamp response. We averaged squared changes over the upper hemisphere before taking the square root. A [single shared lamp](../normal-geometry/FixedResults.md) anywhere within 45° of vertical gave the same ranking after pooling the 164 pairs.

With continuous frost and pair 30 omitted from scoring without refitting, hemisphere drift fell from 30.13 to 29.95 millionths. An overhead lamp gave the opposite ranking. Directions giving an increase occupied only [1.71% of the solid angle](../normal-geometry/CapArea.md) within that 45° cap. Restoring just 0.10% of the total weight to that pair reversed the hemisphere ranking again, even while two high lamps still disagreed. This describes a selected sensitivity case. It gives no estimate of how often the effect occurs outdoors. That comparison scores one lamp at a time.

What changes when two lamps shine together? Return to all 164 pairs and the [0.483% transfer](../penalties/MassTolerance.md) with continuous frost. Give the overhead lamp 95% of the intensity and a lamp tilted about 37° the remaining 5%. Raising the training weight increased diffuse drift under the [combined light](../penalties/TransferSky.md) but decreased it when we averaged the two squared scores separately. Combining light before squaring retains a cross term. The disagreement held at [every azimuth](../penalties/SkyCircle.md) for this mixture. Under equal storm weights both scores increased.

![Tilted light fractions where simultaneous and separately scored lamps rank the two training weights differently](../penalties/sky_figure.svg)

With the original eight-bit frost and equal storm weights, we also combined normals and roughness in a [specular response](../penalties/PatchDrift.md). Across 33 equally weighted directions scored separately, the higher training weight increased RMS drift from 0.03021 to 0.04298. The increase survived every single storm deletion. Without the overhead light, RMS drift rose from 0.00193 to 0.00219. The choice of lighting strongly affected the scale. A [deliberately chosen simultaneous mixture](../penalties/PatchSupport.md) reversed the ranking by only about 10⁻¹² in squared units.

Measurement timing can also change the winner. On the original 164 pairs with eight-bit frost, the higher weight reduced mean absolute light response error by 36.837 millionths when four lamps were read at 120 seconds. [Reading them in sequence](../observations/CrossFittedClock.md) at 15, 85, 155 and 225 seconds on each visit instead increased error by 7.040 millionths relative to the lower weight. We kept the simultaneous reference fixed. Averaging the two sweep directions reduced each method’s error, yet the higher weight still lost.

For squared drift, which storm got which sweep mattered even when we held the counts fixed. There were [48 ways](../observations/SweepFolds.md) to balance the four order combinations within folds as evenly as possible while using each combination 41 times overall. Every count table admitted both signs of the packed drift comparison against each control separately. Recording the order for each pair would make the measurement reproducible. Counts alone leave the ranking unresolved.

### How long can a difference stay hidden?

How long must two frost codes agree before we can discard their different histories? In a [constructed freeze](../inheritance/QuietShade.md), two rime values moved toward the same goal. Both cells produced identical frost bytes for 100 consecutive readings at half-hour intervals. At hour 50 one cell crossed a rounding threshold first. Roughness and normals differed at all 16 sites for one reading. In [exact arithmetic](../inheritance/QuietWindow.md) we can delay this difference arbitrarily by choosing the shared goal. [Finite precision](../inheritance/QuietLimit.md) limits that construction. A run of equal outputs alone gives little guidance about when to discard the underlying state.

The distinction also runs in reverse. In a separate [two-goal construction](../inheritance/QuietSpacing.md), a frost difference is possible at every stamp. Yet after stamp 10 no single history can produce two differences in four consecutive readings. Allowing intermediate goals gives the same worst single-reading contrast and four times the worst four-reading mean contrast. This calculation averages raw material parameters.

Rounding the stored state can make a difference recur indefinitely under a [cyclic input](../inheritance/QuietStorage.md). Under a [selected repeating sequence](../inheritance/QuietReplay.md), exact states produced four frost differences in 17,520 readings. A grid with 12 fractional bits produced 1,170. With [independent fair goal choices](../inheritance/QuietChance.md) the rounded states eventually coincide with probability one. These controls separate what some sequence can produce from what a specified forcing law predicts. Neither establishes the frequency of such effects in the field.

### Scope of the evidence

The data were synthetic and previously inspected. Cross-fitting keeps a pair out of its own fit but cannot undo prior inspection. We measured material parameters at known coordinates and evaluated idealized lighting. The training pairs came from a simulator. The additional stamp and storage tests use their own synthetic inputs. The [two stamp comparisons](ReaderAction.md) use the same 56 sites at 12 seconds in different ways. Changing the order leaves those sites covered in both histories. Omitting the stamp leaves none covered in both. A separate [numerical contact pilot](../contact/PilotResults.md) recorded clearance and queue eviction under prescribed persistence. Its private records cannot establish visible recovery in a production game. None measures a player’s ability to see a difference. Visibility under realistic lighting, filtering and motion still requires an image or observer study.

[Complete scores](../penalties/weather.txt) · [Reproduction entry point](../reproduce.py) · [Extended paper](../PAPER.md)
