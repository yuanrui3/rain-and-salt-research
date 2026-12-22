# Does a steadier ice prediction yield steadier shading?

Rain & Salt Research · Working paper · 21 December 2026

[Supplementary experiments and limitations](SUPPLEMENT.md) · [Data and code](DATA.md) · [Reproduction](README.md) · [Prospective evaluation](PROTOCOL.md)

## Abstract

Does stabilizing ice thickness across update schedules also stabilize shading? We reverse wet and dry periods, then measure the difference between histories at fixed sites. Moving one update during identical subsequent weather changes this difference. We call that change drift.

On 164 previously inspected synthetic storm pairs, increasing the training weight on the interaction between weather order and update timing reduced drift in the predicted thickness contrast by 7.9%. Its error against a common reference rose slightly. An uncorrected solver estimated the contrast more accurately than all six learned corrections.

For the fitted neural material with reference coverage, drift in roughness and shading normals rose by 16.5% and 18.1% with eight-bit frost and by 3.1% and 3.3% with continuous frost. The increase began in the material input. Only 12 pairs showed all three changes together with eight-bit frost. Removing one pair from scoring reversed both continuous increases. Refitting after each omission reversed at least one eight-bit shading comparison in 38 of 164 deletions. When we reassigned training folds, thickness drift fell in all 32 comparisons, while both eight-bit shading drifts rose in 18 and fell in 14. Moving one bend in an increasing roughness curve reversed which fit was steadier on all 164 pairs taken together.

A second test used synthetic contact marks. Averaging two possible drying responses reduced worst-case normal error with the exact material but increased it with the network at all 13 primary probe positions, representing four distinct sets of histories. The largest increase in root mean square error was 9.01 × 10⁻⁷.

A stability test must specify its material and check accuracy separately. Visibility remains untested.

## 1. The problem

Consider a pond after rain followed by a freeze. What would it look like if the freeze had come first? A simulator that predicts the same thickness in both cases can be perfectly stable across time steps while erasing the effect of weather order. Another simulator might add the same thickness error to both cases and preserve their difference exactly.

The renderer introduces a second test. A common thickness error can push one history across a frost threshold while leaving the other on the same side. Two predictions that preserve the physical contrast can then disagree about the change in surface roughness. We ask whether a training penalty that stabilizes the physical contrast also stabilizes the response of a fixed material.

We cross two weather histories with two update schedules. Each history enters the final stretch of common weather with its own reference state. Only the timing of the intermediate numerical update changes between schedules. We follow the signed difference between histories through thickness, stored frost, roughness and shading normals. Moving an actual player action changes the physical experiment.

Section 3.1 tests the training penalty and its sensitivity to individual storms. Sections 3.2 and 3.3 ask what an earlier reading adds when predicting a weather effect or the response to defrost. Sections 3.4 and 3.5 use a stamped film to ask when a change is measurable and what information must survive a gap. Each experiment isolates a different step. None follows one observed surface through the entire process.

### Relation to prior work

[Dorsey, Pedersen and Hanrahan](https://graphics.cs.yale.edu/sites/default/files/dorsey_flow.pdf) stored absorbed water and deposits in surface maps. [Günther, Rohmer and Grosch](https://www2.in.tu-clausthal.de/~cgstore/publications/old/MaterialAging.pdf) computed shading detail from evolving material amounts. [Liu and Ritschel](https://arxiv.org/html/2410.07128v1) fit a continuous appearance process to a visual exemplar. Their temporal coherence and integration tests motivate a further question. At the same surface location, does the effect of changing an earlier event survive a different update schedule?

Consistency under subdivision also has direct precedents. [Deep-OSG](https://arxiv.org/abs/2302.03358) learns variable-time solution operators. [4DGS-JEPA, equation 24](https://arxiv.org/html/2609.25036v1) compares a direct prediction with successive predictions along the same ordered actions. Our [comparison](scope/README.md) crosses two histories with two schedules and follows the resulting signed differences through material evaluation. We make no priority claim for the composition rule.

Consistency cannot by itself identify a response to a new weather schedule. In a [scalar example](observations/Aliasing.md), two smooth models agree for every starting state at every multiple of eight minutes. Both preserve the endpoint under arbitrary subdivision of an unchanged forcing. Yet when wet and dry conditions each last two minutes, the predicted order effects are +1/4 and −1/4 in dimensionless units. Even the unordered endpoints agree. This is a limitation of the observation schedule under a specified model class. It does not explain a measured pond error.

Which extra measurement helps depends on the question. In a [bounded-speed example](observations/Probe.md), observing the first wet endpoint halved the worst-case absolute error in the order effect while leaving zero possible for every reply. Timing a halfway crossing sometimes determined the sign but left the full contrast range possible in the worst case. This distinction holds for the two specified probe families on invented trajectories.

Two other tests help separate consistency from correctness. [Semigroup-JEPA, Appendix D.4](https://arxiv.org/html/2609.10464v1) changes the gravity supplied to a predictor to check whether it uses the conditioning signal. [Counterfactual Quotient Models](https://arxiv.org/abs/2608.22092) learn action differences from synchronized rollouts. Here an error shared by both histories cancels from the measured response, yet it can matter again when a nonlinear map converts state to frost.

[Han et al.](https://www.cs.columbia.edu/cg/normalmap/) show how the distribution of surface normals within a pixel interacts with reflectance. This matters when comparing predictions across a patch. Averaging normals before shading can give a different answer from averaging the intensities of individually shaded sites. Our [spatial tests](area-average/LitResults.md) shade each site first, then ask whether matching the area sampled by prediction and reference changes which method wins.

[Debevec et al.](https://pauldebevec.com/Research/LS/) combined responses to directional lights to relight a captured face. [Usta, Pont and Eisemann](https://research.tudelft.nl/en/publications/targeting-shape-and-material-in-lighting-design/) optimized lighting to emphasize shape and material cues. We ask whether a [single mixture of lights](area-average/JointResults.md) held fixed across sites, histories and methods can reverse a ranking by schedule sensitivity. Given the individual light responses, finding the smallest gap in mean squared drift is a [standard quadratic optimization problem](https://optimization-online.org/2001/05/329/) on a simplex.

Functional observability asks whether measurements determine a particular quantity even when they leave part of the state unknown. [Montanari, Duan, Aguirre and Motter, equation 3](https://arxiv.org/pdf/2201.07256) give the row space test for linear dynamics. [Montanari, Freitas, Proverbio and Gonçalves](https://arxiv.org/html/2301.04108v1) study reconstruction of nonlinear functions of state from time series. Our [drying example](contact/SharedDepth.md) uses static endpoint measurements within a fixed wet mask. The material formula tells us which zone depths must be recovered to determine a signed roughness response. The rank test itself is standard.

When several histories explain a reading, we use the [local optimal recovery formulation of Ettehad and Foucart](https://foucart.github.io/publi/OR_Uncertainty_v2.pdf#page=3). The smallest ball covering the possible response maps gives the optimal worst-case error. Requiring the prediction to come from a physical history imposes a model restriction, related to [conditional identification by Casini, Garulli and Vicino](https://www3.diism.unisi.it/~casini/pdf/TAC_2003.pdf#page=2). Our [contact analysis](contact/RecoveryScope.md) asks when two extreme histories determine this ball and how much approximation error could reverse a comparison between memory rules.

Our contribution is a diagnostic for a simulation coupled to a material. Keeping histories and surface locations paired, we measure how changing the update schedule alters a signed response at successive stages, from physical state through stored frost to roughness and shading normals. We then ask which rankings survive uncertainty in the stored values or the locations being compared. We test these questions with existing physical and learned predictors. The experiments do not establish a new world model architecture.

## 2. Measuring a history effect

Let y be a scalar or vector at a fixed site. For weather order h and schedule s, write the prediction as y(h,s) and the reference as r(h). The same reference applies to both schedules. For the pond, define

    response(s) = y(wet first, s) − y(dry first, s)
    reference response = r(wet first) − r(dry first)
    drift = response(late) − response(early).

We report mean absolute error (MAE) at the endpoint, MAE of the signed response and root mean square (RMS) drift. We form signed differences before taking absolute values or Euclidean norms. For normal response error we measure the distance between two vector differences in a common tangent frame. We retain clear sites and use the same sites in both schedules.

Why keep the signs? In a [two-channel example](scope/Margins.md), two predictors have identical RMS error in each of four images and in all four comparisons that change only one factor. The first predictor makes the same error in the weather response under both schedules, so its drift is zero. The second makes opposite errors, giving RMS drift of about 0.283. The difference depends on how the two signed response errors align. For squared errors on a common support, we give sharp bounds from the average image, weather and schedule mean squares. These bounds do not convert the reported MAEs into drift.

In a [retrospective check](scope/ArchiveResults.md) we reduced each method’s results to three mean squares for endpoints, weather responses and schedule comparisons. These averages alone could certify none of nine strict drift rankings across thickness, roughness and normals. All 27 method–channel intervals included zero under unrestricted residuals. This limits what the summaries establish. The full archive retains the measured interaction.

### When does a stable state contrast stay stable?

Imagine both histories shift by the same amount under a later update. Their difference stays fixed. If one history lands on a steep part of the frost curve and the other is already saturated, the shifts can have different effects on appearance. In fact, a continuous map on a convex domain preserves every such zero-drift contrast exactly if and only if it is affine. The [derivation](penalties/Curvature.md) bounds output drift by two terms. One depends on drift in the full state contrast. The other depends on how far the states move, their separation and how quickly the slope changes.

There is an important restriction here. The uncorrected pond solver rules out this mechanism when we exchange two step lengths under the conditions below. A small departure from equality can still reverse the sign of the change after rounding. In one constructed example, sparse coverage made the effect on roughness very small. [Which changes can the solver produce?](Appendices.md#a-mechanism)

### Matched physical updates

The [synthetic pond model](transition/cell.py) tracks signed heat H in millimetres of ice equivalent and a rime fraction between zero and one. Within a constant weather block, the continuous model obeys H′ = a − b max(H, 0). Ice thickness is max(−H, 0). Wind exposure, radiation, air and water temperature and precipitation enter the coefficients. While ice persists, rime relaxes toward a weather-dependent deposit level. Complete melt clears it. This model supplies a controlled numerical reference and has no field calibration.

The [primary comparison](penalties/Plan.md) used 164 eligible pairs from 512 previously examined synthetic pond pairs. After the weather blocks changed order, each branch entered a common block at its own ten-second reference state. The common block lasted 24, 32, 40, 48 or 56 minutes. Two coarse physical steps placed the intermediate update eight minutes after the start or eight minutes before the end. There were no new observations. This design tests preservation of an existing state difference. The model does not have to infer that difference from raw weather.

Take the 43 pairs with a 40-minute common block. In the early schedule the solver advances 8 minutes, saves its state and advances another 32 minutes. In the late schedule it advances 32 minutes and then 8 minutes. It does both for each weather order. Across all durations, 164 pairs gave 656 combinations of order and schedule. Each pair contributes one drift value per scalar field at a site.

![Four trajectories compare two weather orders with early and late updates. Across 164 pairs, thickness drift fell by 7.9% while eight-bit roughness and normal drift rose by 16.5% and 18.1%.](penalties/design.svg)

A terminal ridge regression corrected heat and rime once, after both steps. The [recorded inputs](penalties/trace.py) were two state values after the first step, eleven fields describing the remaining block and two coarse endpoint values. The intermediate state therefore came from minute 8 or minute 32 in the example. The predictors used 15 standardized inputs, an intercept and 96 fixed nonlinear features. The four validation folds contained 45, 42, 39 and 38 pairs. Both orders and both schedules stayed together, and each pair was scored once. Cross-fitting limits direct reuse within a fit. It cannot undo earlier examination of these histories.

### What training changed

For each state variable, project the four prediction errors onto orthogonal patterns for common bias, weather order, schedule and their interaction. With equal cell weights, both the squared response error and the squared schedule difference penalize the interaction. Each penalty adds four units of interaction weight to the one unit already present in the endpoint loss. The [derivation and checks](scope/README.md#one-error-can-enter-both-penalties) give the relative weights.

We compared weights (1, 5, 5, 1) with (1, 5, 5, 9), keeping the ridge coefficient at 0.05. A third fit multiplied the first vector by 5/3 to match the total weight of the second. Three further fits used endpoint loss alone or emphasized just history or schedule. Two numerical formulations agreed on all 24 fold-level fits before clipping. A separate scalar calculation checked 20 physical endpoints.

A frozen [915-parameter material network](materials/README.md) received predicted frost at 16 fixed coordinates per branch. The frost input was 0.85 times the rime fraction multiplied by a smoothstep of thickness from zero to 1.6 mm, then rounded to the nearest multiple of 1/255. The ten-second reference supplied the coverage mask, which stayed fixed across schedules. The material target was analytic. A [retrospective audit](penalties/README.md#did-the-compared-runs-receive-matching-inputs) verified weather, state handoffs, coverage and frost inputs across the three physical controls and six learned methods. Supplying reference coverage isolates the material response and removes the need to predict where ice is visible.

## 3. Results

### 3.1 Less thickness drift coincided with more material drift

| Measure | Lower weight | Higher weight | Scaled control | Uncorrected solver |
|---|---:|---:|---:|---:|
| Thickness response drift (mm) | 0.00127917 | 0.00117838 | 0.00130163 | 0.00041013 |
| Thickness response MAE (mm) | 0.00163026 | 0.00163155 | 0.00163189 | 0.00032035 |
| Roughness response drift | 0.00066049 | 0.00076980 | 0.00069781 | 0 |
| Normal response drift | 0.00010193 | 0.00012034 | 0.00010608 | 0 |

The higher weight reduced thickness drift relative to both weighting controls. Its thickness response error rose slightly against the lower weight and fell slightly against the scaled control. Both comparisons held with the two-second reference. Roughness response error decreased, while normal response error and both material endpoint errors increased. The correction failed the [joint decision rule](penalties/README.md).

The uncorrected solver had lower thickness response error than all six fits. Its zero material drift has a different explanation. In a [replay of all 328 histories](visibility/Results.md), reversing the steps changed thickness and rime in six histories. Each change reached continuous frost. Rounding erased all six changes, and reference coverage independently masked all six. Zero drift therefore coexisted with nonzero shading error.

#### The increase began before shading

At the [material input](penalties/Path.md), rime drift rose by 0.30% despite the improvement in thickness. Frost drift rose by 0.82% before rounding and 21.58% after rounding. Omitting pair 30 reversed the continuous change at the input to the network. Both shading measures followed the direction of the frost input in all four comparisons across precision and inclusion of pair 30.

With eight-bit frost, the higher weight increased roughness drift by 16.55% and normal drift by 18.06%. When we [removed only rounding](penalties/Precision.md), the increases persisted at 3.12% and 3.34%. The absolute differences between weights were 10.54 and 9.97 times as large with rounding. This comparison measures sensitivity to storage precision. We did not test whether a viewer could see the difference.

[Comparing signed tilts on the sphere](normal-geometry/Results.md) preserved all four normal rankings on the original folds. We carried each tilt between the two midpoint directions by parallel transport. With eight-bit frost across all 164 pairs, RMS angular drift rose from 101.929 to 120.335 microradians. With continuous frost and pair 30 omitted from scoring, it fell by 0.373 microradians. Bounds from the endpoint directions alone established the ordering in each comparison.

A [directional lighting test](normal-geometry/LampResults.md) retained the same four rankings. We squared the change in a diffuse lamp response before averaging over upper-hemisphere directions. With eight-bit frost on all pairs, RMS drift rose from 58.53 to 69.08 millionths of a unit response. The continuous comparison still reversed when pair 30 was omitted. This test excludes shadows and specular reflection.

A [single fixed lamp](normal-geometry/FixedResults.md) gave a stronger result for eight-bit frost. The higher weight increased drift for every lamp within 45 degrees of vertical, with or without pair 30. The same held for continuous frost on all pairs. With continuous frost and pair 30 omitted, the higher weight increased drift directly overhead but reduced it at a 45-degree tilt toward negative x. Both lamps faced every tested normal.

The same three uniform rankings hold for a [shared distribution of illumination](normal-geometry/Sky.md) confined to that cap. All tested normals face every such direction, so diffuse illumination depends only on the weighted sum of directions. A four-site example shows how varying only the local light azimuth can reverse a uniform ranking. On the fitted fields we [checked every assignment](normal-geometry/AssignmentResults.md) of two lights at 45° from vertical to 16 sites. All 65,536 assignments increased drift at the higher weight in both eight-bit comparisons and the full continuous comparison. All decreased it with continuous frost and pair 30 omitted.

When [each site could take any high direction](normal-geometry/LocalResults.md), all four comparisons admitted both signs, even with the lighting fixed across storms and predictors. For the full eight-bit comparison the maximum increase in squared drift was more than 15,000 times the maximum decrease. The reversal establishes sensitivity to spatial illumination. Its visibility remains unknown.

#### How much of the material input can we discard?

We tested the shading response separately from the physical update. At the same 16 sites, we required a single code to work for every pair of frost readings with either history’s coverage held fixed during reconstruction. The numerical tolerance was 1/255 for the absolute error in the roughness difference and the Euclidean error in the difference of normals.

[Bounding each endpoint](frost-code/Results.md) to half that tolerance required all 218 frost indices in an ordered code with integer representatives. [Testing the difference directly](frost-code/SignedResults.md) required exactly 109 labels for each material. The even indices had to remain distinct. Rounding each odd index down by one worked because the roughness errors had the same sign and the normal errors were small enough. This saves one byte per eight frost readings.

That error bound concerns one subtraction. Drift compares the results of two subtractions. With [seven-bit frost](frost-code/DriftResults.md), both drift rankings survived on the original folds, even though roughness drift for the lower weight more than doubled. On 32 alternative assignments of the same storms to training folds, replacing eight bits with seven reversed both rankings in 11 assignments and one ranking in five. Each signed response remained within tolerance.

The saved readings cannot replace the state needed to advance the pond. Two ice thicknesses, 1.61 and 1.62 mm, gave [identical stored bytes](frost-code/Methods.md) at the same rime fraction. After the same half hour, all three bytes differed. [Appendix B](Appendices.md#what-a-stored-reading-can-replace) separates this loss of physical information from compression of a fixed shading input.

#### The pooled result depended on which storms trained each fit

Lower thickness drift coincided with higher roughness and normal drift in 12 of 164 pairs with eight-bit frost and 26 of 164 with continuous frost. In the [analysis with fixed fits](penalties/Concentration.md), the eight-bit pooled directions survived every single-pair and whole-fold omission. With continuous frost, omitting the same single pair from scoring reversed both material increases. We retained that pair.

Each pair also contributed to training the corrections for three other folds. When we [refit after each deletion](deletion/Results.md), the three directions survived 126 of 164 deletions with eight-bit frost and 162 of 164 with continuous frost. The two continuous exceptions were pairs 30 and 106. Only three of the 38 eight-bit failures involved a pair that itself displayed the pooled pattern. Checking just the 12 individual examples would have missed the other 35. With [continuous frost](deletion/Overlap.md), one of the two failures involved an individual example. These overlapping deletions measure sensitivity to the sample.

[Changing only the four training folds](fold-choice/Results.md) retained all 164 pairs and the weather group counts in each fold. Thickness drift fell in all 32 alternative assignments. With eight-bit frost, roughness and normal drift both rose in 18 assignments and both fell in 14. With continuous frost they rose together in 22 and fell together in eight. All assignments reused the same storms.

[Matching the same splits across precisions](fold-choice/Precision.md) showed that rounding reversed both material comparisons in 11 of 32 alternative splits. Eight went from greater drift to less drift in both channels, and three went the other way. In two other splits only one channel reversed. This retrospective count describes how sensitive the ranking was to storage precision. It leaves the accuracy of each fit open.

The two changes of precision each reversed both rankings in 11 alternatives. [Only five splits belonged to both sets](frost-code/Paths.md). In those five, the higher training weight increased both drifts with continuous frost, decreased both with eight bits and increased both again with seven bits.

Even a reduction in both physical coordinates need not survive their combination. The higher penalty reduced thickness and rime drift separately in seven alternative splits. In [four of those seven](state-metric/Results.md), the mean product of their signed drifts rose enough to increase drift in a positive weighted average of the two scaled coordinates. This diagnostic precedes the actual frost conversion.

#### The material curve and lighting determine what survives

With all 164 pairs, the higher weight gave more drift for every [quadratic roughness response tested](spill/RankingResults.md) at fixed coverage with both precisions, even when the 16 sites used different fixed curves. After omitting pair 30 from scoring, two increasing curves gave opposite rankings with continuous frost. The higher weight still gave more drift throughout the family with eight-bit frost.

A single change of slope allowed either ranking even with all 164 pairs. [Moving the bend](spill/HingeResults.md) between frost fractions near 0.401469 and 0.501761 while keeping the slopes at 0.18 and 0.66 changed higher-minus-lower RMS drift from +60.81 to −68.01 millionths of a roughness unit with continuous frost. The reversal survived [smoothing both bends](spill/HingeResults.md#does-the-reversal-require-a-sharp-corner). Eight-bit inputs also allowed opposite rankings, though the higher weight always gave more drift when the second slope was at most the first. We chose these examples to test a universal ordering.

![Two increasing roughness curves. The higher training weight raises drift at the earlier bend and lowers it at the later bend.](spill/hinge.svg)

A test of one bend can miss a reversal even if we also test every mixture of two curves that bend at sampled frost levels. In [five invented pairs](spill/ThreeDrops.md), the difference in mean squared drift was positive along every edge of a triangle of such curves and negative at its center. Averaging the curves introduces cross terms when we square the drift. We therefore [test the sign over mixtures](spill/ConcavityPlan.md) and allow an unresolved answer when neither a bound nor a counterexample settles it.

For the [164 synthetic pairs with eight-bit frost](spill/ConcavityResults.md), the higher weight gave more roughness drift for every increasing concave curve whose secant slopes stayed between 0.18 and 0.66. Every entry in the difference of the two matrices of mean products was positive. A constant slope of 0.18 attained the minimum difference in mean squared drift, 2.51938 × 10⁻⁸. The ordering survived omission of pair 30 from scoring. This result depends on precision and shape. With continuous frost a single decrease in slope could reverse the ordering.

We first scored each lamp separately and averaged the squared drifts and errors within two groups. With eight-bit frost, [RMS drift in the light response](area-average/StormResults.md) rose by 17.71% under eight planar lamps and 15.65% under four off-plane lamps. Error against the fixed synthetic reference rose in both groups. Ten of the twelve individual directions showed more drift. Averaging intensity over the 16 registered sites retained most of the increase.

We then [averaged the light signals before scoring](area-average/JointResults.md#does-averaging-the-lamps-change-which-model-is-more-accurate) with equal lamp weights. Drift still rose in both groups. The accuracy ranking changed only for the four off-plane lamps. There, the higher weight moved the midpoint of the two predictions closer to the target by enough to offset their greater disagreement.

Update timing changed which fit was more accurate. With a 50% chance of an early update, the higher weight lost three of four response comparisons against the lower weight. At 93% it won all four against both controls. The normal vector set the highest cutoff at about 92.53% against the lower weight. [Reweighting the same errors](article/Schedules.md) assumes timing independent of the storm. The eight failures on material drift and endpoint errors remained. The coarse solver won every response comparison at every mix.

[Appendix B](Appendices.md#b-sensitivity) examines timing, predicted coverage, worst cases, rounding conventions and individual storm contributions.

### 3.2 Earlier readings primarily reduced a shared error

In a [separate development comparison](development/README.md), a physical estimator inferred local wind exposure in 96 new synthetic storms at 16 new sites. It compared either the last reading or three hourly readings with a bank of 4,096 candidates. Each reading contained quantized coverage, thickness and frost. We replayed the same two future weather blocks in both orders, followed by a common ending, for each estimate.

| Windy case, continuous reference | Last reading | Three readings | Reduction |
|---|---:|---:|---:|
| Endpoint thickness MAE (mm) | 0.015802703 | 0.005156158 | 67.37% |
| MAE of the signed order effect (mm) | 0.001743947 | 0.001535617 | 11.95% |

The history-minus-last endpoint difference was −0.010647 mm. Its 95% paired percentile interval was −0.018010 to −0.005493 mm using 5,000 whole-storm resamples. This interval applies only to endpoint error. Both advantages persisted under a two-second reference. Both disappeared when the observation period had no wind, leaving local exposure unobservable from the readings.

![Three readings primarily reduced the component of thickness error that cancels when the two weather orders are subtracted.](development/shared.svg)

At a site where both predictions miss in the same direction, subtracting them cancels the smaller error magnitude. Otherwise it cancels none. Mean endpoint error equals this average shared magnitude plus half the mean absolute error in the signed order effect. About 99.02% of the endpoint improvement was in the shared magnitude under either reference. This [decomposition](development/Shared.md) describes aggregate errors. It cannot tell us what fraction of sites improved.

A bank of 128 candidates passed all six development tolerances. Two roughness tolerances had remained unresolved in training. The six cost intervals compare bank sizes with three readings and have no simultaneous coverage guarantee. Operation counts alone cannot establish a speedup.

### 3.3 An action exposed errors that weather order alone missed

On [512 synthetic windshield nights](chronology/README.md), we subtracted frost after 180 seconds parked from frost after 180 seconds idling with automatic defrost. We then subtracted the cold-first response from the rain-first response. This difference measures how the preceding weather changed the effect of the action.

What if we require the same history to get the same arrival code at both solver resolutions? A shared [five-bit threshold table](memory/StableResults.md) separated the two orders on 510 of 512 nights. It failed the requirement to separate every night. One pair of reading ranges overlapped directly. A chain of ranges from other nights connected a second pair. Neither collision can be resolved by adding thresholds while keeping the code nondecreasing and stable. An explicit order bit distinguishes the histories by construction.

We then required the table to distinguish the orders on every night and [minimized how many histories changed codes](memory/ChangesResults.md). Repositioning 28 thresholds reduced that count from 26 to four. With 30 thresholds only two of 1,024 histories changed codes. Even an unrestricted number of thresholds could not lower it further. These thresholds used all the training readings. We did not test prediction on new nights.

A five-bit save code can still need a precise input. To [preserve every nominal label](memory/MarginResults.md) under arbitrary errors up to half a grid spacing, 16 fractional bits failed and 24 sufficed. Removing both limits on cuts and code changes gave the same boundary. Once the uncertainty intervals join two orders through a chain of readings, no deterministic encoder can give each interval a constant label while separating that pair. The guarantee concerns these training inputs and allows errors of either sign. It gives no failure rate for ordinary rounding.

The [shared grid test](memory/PhaseResults.md) fixed the midpoint thresholds and varied one alignment for all readings. At 16 fractional bits no alignment preserved every label. With zero offset, 190 of 2,048 readings changed labels and 21 of 1,024 order comparisons collapsed. At 22 fractional bits about 5.6% of alignments worked. At 23 about 75.9% worked. Neither set included zero. At 24 every alignment worked. With the original thresholds on occupied readings no alignment passed at any tested precision from 12 through 24.

[Rebuilding the table](memory/RecoveryResults.md) on the grid with 16 fractional bits recovered five lost distinctions. The other sixteen pairs already had equal rounded inputs. The table needed 26 cuts, or 416 bits with a known count, plus five bits per reading. At the two-second step the lower bound on mean defrost response error fell from 0.001793 to 0.000025. At ten seconds it fell from 0.000999 to 0.000962. All six bounds fell, including roughness and normal change. Across solver steps 28 histories changed labels compared with eight under the fixed table. Lower bounds alone cannot establish better predictions.

We then [held the fitting labels fixed](memory/SlackResults.md) in four folds, each with 384 fitting and 128 excluded nights. Moving cuts within gaps left every fitting code unchanged. The pooled number of merged order pairs on excluded nights ranged from 76 to 80 out of 1,024. Only 16 were inevitable after rounding alone. The lower bound on mean defrost response error ranged from 0.016453 to 0.017169. These extrema deliberately use excluded information to quantify ambiguity. They cannot establish forecast accuracy.

The [forecast sensitivity test](memory/TransferResults.md) found no conflict among the pooled minima. For the quadratic forecast using integer code ranks, both shading excesses at the best frost response were zero. As an additional check, all three independently minimized objectives selected identical cut vectors in every fold. These placements use excluded outcomes. Among the fixed rules, the midpoint reduced frost response error from 0.183676 to 0.183581 even though it merged 78 order pairs compared with 76 for the upper rule. Fewer collisions alone did not select the more accurate rule.

For [uncertain readings](memory/RobustResults.md), a separate nonexpanding decoder per night could achieve mean worst-case defrost error of 0.268875 at radius 1/512. Giving it weather order reduced this optimum to 0.007867. These are descriptive fits with access to the targets. The [triangle bound](memory/Triangle.md) never improved on disjoint pairings in the primary setting. It improved on one night at slope 64, with a mean excess of only 5.80 × 10⁻¹⁰.

In both the two-second and ten-second replays, [all 121 collisions in each replay](memory/ChordResults.md) ruled out the exact midpoint of the two joint frost and roughness responses. Choosing either target still attains the lower bound for mean distance. Minimizing the larger distance requires the midpoint to reach that bound. The [five-site argument](memory/ChordPlan.md) shows why a single pair of frost values cannot produce it through this analytic material. The result gives no estimate of the gap's visibility or size.

Four-fold regression with initial temperature, weather and an order flag predicted a positive interaction on every night under two-second replay. Adding a four-bit arrival frost reading cut mean absolute interaction error from 0.3014 to 0.1906 on the unitless frost scale. It recovered 14 of 22 negative signs but lost 21 of 486 positive signs, including four predictions of zero. The order flag already allowed reconstruction of the weather sequence. The additional reading helped this predictor, without establishing a minimum memory requirement.

On the 508 nights with a resolved sign, adding the frost reading yielded seven fewer correct signs. [Overall accuracy](chronology/Accuracy.md) fell from 486/508 to 479/508. With equal weight per sign, the reading raised balanced accuracy from 50.00% to 79.66%. The ten-second comparison also lost seven correct signs overall. All 512 nights contributed to the error estimates, including the four whose reference signs were unresolved.

An error shared by both action responses can disappear in the interaction. For each night we counted the smaller absolute response error if both errors had the same sign, and zero otherwise. At two seconds this [overlap](article/Action.md) rose from 0.017988 to 0.020264 with the extra reading, even as mean absolute response error fell from 0.168704 to 0.115585. We saw the same pattern at ten seconds on the same nights. This retrospective check shows why we retain each response alongside the interaction.

We also held the forecast fixed and changed the material that converts frost into a shading normal. The analytic material at the forecast states gives one error vector for the interaction. Replacing it with a fitted material adds a second vector. Project both onto the same uniformly random direction. When the projections oppose, the smaller magnitude cancels. The mean magnitude of a projected vector is half its length, so the three archived mean lengths determine the [mean overlap](cancellation/ProjectionResults.md) without resampling any directions.

![The projected overlap absorbed less than half the extra material error in each two-second comparison.](cancellation/projected.svg)

For the network without an arrival reading at two seconds, the overlap absorbed 47.47% of the mean absolute projected material error. The [angular bound](cancellation/ProjectionPlan.md) gives a **15.34% lower bound** on the probability of opposite signs over uniformly chosen nights, sites and directions. The two percentages have different denominators. The first falls below the 50% needed to reduce mean distance. The [squared distance](cancellation/README.md) nevertheless fell by 0.393% because it gives larger errors more weight. This projection is a mathematical diagnostic of signed errors, with no lighting or visibility model.

The value of remembering weather order also depended on whether mistakes affected both histories together. Under the lighting choices we tested, adding the frost reading gave a more consistent advantage than choosing one material over another. [Flag errors, site matching and lighting](Appendices.md#c-defrost)

On those same nights, the neural material and the lookup table received identical replayed frost values at 64 sites per night. On the two-second replay, mean squared error in the signed interaction of shading normals was 1.909 millionths for the network and 1.542 millionths for the table. The table also had lower roughness error. How much reference evidence supports this ranking? In a [missing-trace analysis](observability/TraceResults.md), a single trace contained all four endpoints at one site on 128 nights, or 512 outputs. Losing a suitably chosen trace allowed either ranking for each channel, even when equal frost inputs at that site had to give equal outputs. That calculation allowed any upper-hemisphere normal and roughness in [0,1]. All actual traces were present.

We next [limited how far a normal can turn](observability/RateResults.md) between two frost values using a derivative bound from the synthetic material. At two seconds this reduced the width of the enclosing interval for the normal error difference from 250.7416 to 20.2255 millionths. Even so, replacing one trace with a feasible sequence of unit normals changed the network minus table difference from +0.3671 to −10.6116 millionths. The allowed sequences respect the rate limit and the zero-frost value but need not follow the full reference equation. This tests the information available after a loss of evidence, without changing the complete-data ranking.

#### Can a smaller material preserve the effect of an action?

We tested two ways to spend 73,896 bytes per tile. One stored the mean surface and two directions of variation. The other stored three surfaces and supplied the uniform clear state as a constant. Across eight synthetic tiles, the mean-based method lowered roughness error but raised angular error on every tile. Neither method was better on both measures. The [equal-size comparison](texture/Results.md) uses the 95th percentile of errors at fifteen intermediate frost levels.

A third method used the clear state and three directions of variation. It estimated changes between adjacent frost levels more accurately than sixteen independent maps, despite larger errors between levels. We therefore compared these two encodings in the [defrost replay](texture/InteractionResults.md), crossing the eight tiles with all 512 training nights. The table gives mean squared normal error in millionths at a two-second time step. The interaction subtracts the cold-first action response from the rain-first response.

| Representation | Bytes per tile | Individual endpoints | Interaction |
|---|---:|---:|---:|
| Sixteen maps | 393,600 | 2.7243 | 3.0010 |
| Three directions from clear | 73,896 | 3.3964 | 2.8116 |

The smaller representation had larger endpoint error but smaller interaction error because more error cancelled across the four branches. The [decision rule](texture/InteractionPlan.md) required this reversal in the pooled means and on at least seven tiles. Only five tiles met both inequalities. The comparison failed that criterion.

All 64 sites on each tile fell in the same corner of a 4 × 4 compression block. [Moving only the grid](texture/OffsetResults.md) changed which neighbours shared a palette. The pooled result held at all sixteen positions, but only three positions also met the seven-tile requirement. Averaging losses over positions before comparing the two methods gave eight supporting tiles. [Two constructed examples](texture/Averaging.md) show why these answers can differ even when all normals lie within 0.6° of vertical. A claim about one fixed texture layout requires results for that layout. We did not measure visible quality or game performance.

We then let [each 4 × 4 block choose](selector/Results.md) between three stored surfaces and three basis directions, both anchored at clear. Level chose the encoding with smaller normal errors at the sixteen frost keys. Change used errors in the differences between adjacent keys. Neither used the weather or action examples to choose. Change selected the basis for 8,188 of 8,192 blocks, including all 512 sampled blocks. It matched the basis throughout the replay at an extra 200 bytes per tile.

At the original sites, Change reduced the mean squared error of the normal interaction from 3.036 to 2.812 millionths compared with Level. It improved five of eight tiles, below the seven required. Keeping the encodings fixed and averaging over all sixteen sites in each sampled block reversed the comparison. Change increased error on every tile, from 5.521 to 5.702 millionths on average.

A [breakdown of the reversal](selector/Placement.md) held fixed the number of blocks of each type chosen by Level on each tile. Compared with randomly placing those same choices, Level saved 0.061 millionths at the original corner and 0.424 millionths across the sampled blocks. The latter saving outweighed the benefit of using the basis everywhere. Thirteen of sixteen positions favoured Level in the pooled comparison. These positions share the same blocks and weather histories.

### 3.4 Recovering a contact effect and ranking materials require different precision

A forecast can be useful even when the experiment cannot reliably distinguish two implementations. We tested this distinction on a [synthetic film](contact/README.md). We added a mark at three seconds in one branch, left it out of the other and applied the same partial wash at seven seconds. Both materials received the prescribed film state. A control predicted zero change between branches. This isolates the material comparison from prediction of physical recovery.

For each of 165 interior sites, we subtracted the unstamped reading from the stamped one. Here we used mean squared error in that signed change, separately for roughness and the normal vector. The [reference fields](shift/Plan.md) were sampled by bilinear interpolation on a 10 mm grid. Both methods faced the same translated reference. For fixed predictions p and q and reference change d, their difference in squared errors is

    ‖p − d‖² − ‖q − d‖² = ‖p‖² − ‖q‖² − 2(p − q) · d.

The right side is affine in d. Within each interpolation cell it is therefore affine in each translation coordinate with the others fixed. The extrema over a rectangular region occur at cell corners, including the points where a grid line cuts the region. This gives [attainable bounds](shift/Results.md) without sampling a few convenient shifts.

At eight seconds, both the network and the fitted table beat omission on both channels for every shared translation up to 2.5 mm per axis. On each channel considered separately, that same uncertainty allowed either method to win. At exact registration the table won both comparisons. A tie first became possible at about 0.288 mm for roughness and 0.034 mm for normals. Allowing each branch its own translation up to 2.5 mm could even let omission win either normal comparison. We bounded each comparison separately, so the shifts that reverse those rankings may differ. The roughness comparisons with omission remained strict.

![At eight seconds, the two contact-aware methods retain an advantage over omission across larger shared shifts than the table retains over the network.](shift/limits.svg)

At twelve seconds the unstamped field was constant, so separate translations and a shared translation gave identical bounds. Before stamping, after removal and after record eviction, all three methods tied. These distances quantify sensitivity to registration in a constructed field. They do not measure camera accuracy or human perception.

**Can one height per site preserve the mark?** Summing height differences around a square always gives zero. Slopes inferred from shading normals can violate this constraint. At twelve seconds we gave the decoder the unstamped normals and [encoded the slope changes](hodge/Results.md) of the analytic material. With slopes assigned to outgoing edges, 25.98% of their squared magnitude lay outside the space of height differences. Assigning them to incoming edges gave 16.02%. Even the best unquantized height fit had 3.31 and 2.60 times the slope RMS error of a direct 214-byte code, respectively. Encoding the two perpendicular components separately beat both direct and cosine coding on outgoing edges only. The limit applies to the specified grid differences. It does not bound the error of arbitrary scalar decoders.

The best height fit for slopes need not give the best normals. In a [retrospective check](hodge/Normals.md) we bounded normal error for every height texture under the same decoder. If the total normal error is small, no site can tilt arbitrarily far from its target. This lets us transfer the slope bound to distances between unit normals. At twelve seconds the analytic material gave lower bounds of 0.004738 and 0.003781 RMS on outgoing and incoming edges, respectively. Direct stayed below 0.001716 with either assignment. Integer checks verified the separation on the replayed directions and stored bytes. These numbers do not tell us what a viewer would notice.

The same argument can [localize unavoidable normal error](hodge/Local.md) to three sites around a single grid square. Only the signed circulation of the slope change and the target tilt on those sites enter this bound. A constructed example shows the leading constant is sharp for small slopes. This gives a local diagnostic for the height decoder. We have not evaluated its spatial distribution on the stamp.

[Lossless repacking](hodge/StripResults.md) changed the storage comparison. The 214-byte Direct record at twelve seconds took 77 bytes, or 81 with an offset. The spatial method failed the primary test. A set of occupied positions was cheaper than row spans. Across 36 nonzero Direct records on this trajectory, indexed storage fell by 53.7%. The original quantization errors stayed unchanged. Six indexed Split records grew larger than the fixed baseline. These are synthetic record sizes only.

A [conventional compression control](hodge/SeekResults.md) narrowed the advantage. The four-mode format used 3,566 bytes versus 4,366 with independent DEFLATE for those same 36 records. It lost by 79 bytes on Cosine. Across all 54 Direct records, including zero changes, compressing nine visits together used 2,674 bytes versus 3,836 for the four-mode format. Under whole-group reads with a resident index the corresponding mean payload rose from 67 to 442 bytes per visit. These costs describe archived outputs. A predictor during play cannot rely on future visits.

Even with perfect alignment, the area being compared mattered. When we averaged only the reference over a centred 5 mm square, the network beat the table on both channels at both active times. When we [averaged predictions and reference over the same square](area-average/Results.md), the table won all four. Its lead held at every matched width from 0 to 10 mm. These measurements average material components before lighting. They cannot establish how the surface would look in a photograph.

We then [shaded the sites before averaging](area-average/LitResults.md). The same reversal appeared in all four comparisons of two light groups at two times and in 19 of 24 individual light and time pairs. Both models were much less accurate when only the reference was averaged. Their mean squared errors were about 493 to 1,694 times the matched errors. These probes use a synthetic light response and the same surface throughout.

A lower mean error in all four comparisons need not imply a single offset at which a method wins all four together. [How the distribution of shifts affects the ranking](Appendices.md#d-registration)

### 3.5 What should still be there when the viewer returns?

On returning to a site, the viewer may find a different surface, a different view of the same surface, or both. We first test whether the surviving observations fix the physical effect of an action. We then ask how to predict its appearance when several histories still fit. Finally we test whether we have compared the same points on both visits.

#### What wet areas reveal about depth

A [return example](Appendices.md#what-must-survive-a-time-skip) separates a change in event timing from a change in update timing. [Opening a passage](spill/GateResults.md) just after a flood can leave a bank drier than opening it beforehand. Even the final geometry and the full water level history can agree. Replaying this synthetic example from water levels requires the opening time or equivalent information about past access.

In a [terrain sensitivity check](spill/DatumResults.md), counting contact at exactly the water level gave an effect of opening time in 5 of 360 histories. Requiring positive depth gave 59. A later wetting can erase an earlier difference, so stricter contact can leave more differences intact. Just three histories retained an effect across every allowed perturbation of the bank and wall heights. The comparison fixes water levels and omits travel time.

For the stamp we withheld the amount of drying between eight and twelve seconds. We supplied both starting fields and both current wet-area maps over all 221 sites. The target was the remaining stamped minus unstamped film thickness at each site. The maps [uniquely determined the target in just 1 of 97 uniform drying cases](contact/ReturnResults.md). One exact depth measurement at the initially deepest stamped site resolved all 97 because it remained wet throughout the tested range.

With [independent drying on the two sides](contact/ZoneResults.md), a single depth reading no longer sufficed. Even supplying both exact surface totals alongside the maps left two of eight mask regions ambiguous for continuous losses. The integer grid detected only one. The largest continuous separation between indistinguishable signed fields was 0.063469 mm RMS. Any deterministic answer must therefore miss by at least 0.031734 mm RMS in one of the two cases attaining that separation. One depth measurement in each zone resolved every case under this loss model.

#### The missing information depends on the material

We [tested eight distinct pairs](contact/AppearanceResults.md) selected for physical ambiguity. For each pair the best prediction shared by both histories is the midpoint of their true signed material responses under squared error. With exact film maps, the network and a fitted table each beat that midpoint on all eight pairs for both roughness and normal vectors. A linear roughness model beat its own averaged prediction on all eight but beat the target midpoint on only one. A more responsive model can still have too much bias to exploit the additional information. The [roughness formula](contact/RoughnessBound.md) guarantees that at least 0.276 times the physical RMS separation survives numerically in this material when both masks match. This result concerns synthetic parameters on one surface. Pixel visibility remains untested.

In all 40 original combinations of mask region and measurement choice, supplying the signed thickness field determined the signed roughness field. We then [restricted drying to sites wet in both branches](contact/CommonResults.md). Two histories agreed on both masks, both totals and every signed thickness value. Their signed roughness and normal responses differed by 0.001189 and 0.000517 RMS respectively. The linear base and repeated-input controls both gave zero separation. One additional wet depth in either drying zone resolved this example. The [minimum number of affine readings](contact/ProbeCount.md) depends on which zones can change the material response.

![Moving equal total loss from the upper right to the upper left changed the stamp's roughness effect at 43 sites while its depth effect stayed fixed everywhere.](contact/common.svg)

#### Choosing a prediction when several histories fit

To study what a small sensor could recover, we allowed a [nine-site probe](contact/PositionResults.md) to be off by one centimetre horizontally. With errors up to 1/256 mm per reading, saving just the change in depth instead of the final depth reduced worst-case uncertainty about where drying occurred at five of 13 positions, tied at one and increased it at seven. Retaining both depths reduced that uncertainty relative to the change alone at all 13 positions. These are exact bounds under assumed errors on a synthetic film. The [same ordering holds for worst-case roughness error](contact/RiskResults.md) in these two comparisons at this error bound.

Some readings distinguished more histories without reducing worst-case error. At +2 cm a moving probe could hide pairs of histories that a final depth reading distinguished. Every extra interval was too short to change the largest error. Combining [interval coverage](contact/CoverResults.md) with the [slope bound](contact/RiskSlope.md) settled the [last comparison](contact/LastInterval.md). Across six comparisons, four error bounds and 13 positions there were 150 ties and 162 strict orderings. The optimum permits any signed roughness map. A [single physical state](contact/Admissible.md) imposes an additional constraint.

We [reused the 260 probe observations](contact/AdmissibleResults.md) selected for maximum ambiguity in the allocation of drying. In the primary comparison with both depths and errors up to 1/256 mm, requiring a physical history raised worst-case roughness error slightly at all 13 positions. Also requiring that history to explain the readings added no error there. Across all settings, 56 observations admitted disconnected sets of histories. In 48 of 56, the second constraint raised the error by more than 10⁻⁹ RMS. In 16 two-point sets the predictor had to choose one extreme, doubling the error relative to the unrestricted map. These are observations selected for physical ambiguity, so the counts do not estimate how often a player would encounter such a choice.

#### A rule that helped the analytic material hurt the network

We next propagated the uncertainty through a further event. For the [signed normal response](contact/ContinuationResults.md), the smallest and largest plausible drying allocations sufficed to attain the unrestricted worst-case optimum after each of six known events. A derivative bound covered the entire path, even when some sites dried completely. The control retaining only the feasible allocation closest to the middle of the range had higher error at all 13 primary probe positions. Its largest excess there was only 2.23 × 10⁻⁷ RMS. This result assumes a known analytic material and a known next event. It does not show that two histories suffice for arbitrary future observations.

With the fitted shader, [averaging the two extreme histories’ responses](contact/TransferResults.md) increased the neural model’s worst-case error at all 13 primary positions, which represented four distinct sets of possible histories. The largest increase was 9.01 × 10⁻⁷ RMS. The fitted table improved at four positions and lost at nine. We kept the analytic reference fixed. With the network, averaging the two predictions moved the answer farther from the optimal centre in every primary group. The ordering also depended on the event. Under complete clearing both rules tied everywhere. This reversal concerns a fixed way of using extra information, with no evidence that the difference is visible. A [retrospective bound](contact/RecoveryScope.md) shows that a uniform signed response error no larger than 6.63 × 10⁻⁹ RMS at the three histories used in each comparison would preserve every primary win for the two-history rule at the 10⁻⁹ tolerance. This sufficient bound depends on the smallest analytic advantage.

#### Checking the same site across a gap

A shading test that compares only adjacent frames can miss a change made while a point is out of view. We [followed 216 points through two turns](motion/ReturnResults.md) of a synthetic sphere. One control reversed the tangent components of each shading normal whenever the point re-entered the accepted viewing range. All 2,016 adjacent comparisons indicated stability. Across all 278 gaps the normals changed, by 11.09° on average. Checking only the same pose one turn later also had a blind spot. A sliding pattern passed all 216 return comparisons despite changing by 7.34° on average between adjacent views. Both directions of rotation gave the same summary. These angles refer to the object frame.

A simple example shows why we need the same sites on both visits. Two [constructed profiles](hodge/Offsets.md) have identical height histograms and identical distributions of signed slope at every integer spacing. A change from one to the other alters the normal on 16 of 31 intervals. A comparison of those distributions alone cannot distinguish this change from a return to the original surface. Before attributing a discrepancy to the material, check what the observations can resolve at each site.

#### How encoding and recording time affect the reconstructed stamp

A later discrepancy can come from the stored surface even when the simulated weather is identical. We held the physical trajectory fixed and varied two things separately. First we changed how a pair of complete maps was encoded. Then we changed when a single history was recorded.

The [paired experiment](hodge/PairResults.md) counted both complete maps, including the borders. At eight seconds, storing the mean and half difference in a fixed chart reduced error in the signed stamp response by 49.5% relative to coding the branches separately at the same 476 bytes. Using a spherical midpoint and transporting the half step made the endpoints slightly more accurate and the response slightly worse. At twelve seconds, the primary comparison, those last two methods tied. One branch pointed straight up everywhere. Both methods then encoded the same field twice. These results use the analytic material with the outgoing Split transform.

A separate [geometric check](hodge/ChordFloor.md) considers a format that stores the normal difference directly. Suppose both original normals point straight up. A tiny stored difference pointing equally up and sideways forces their reconstructed midpoint to lie in a tilted plane. Even as the difference shrinks toward zero, the smallest mean squared error of the two unit normals tends to 2 − √2. A horizontal difference of the same size allows both errors to vanish in the limit. This constructed example assumes exact reproduction of the stored vector. The paired codecs above reconstruct two normals and do not impose that constraint.

Can the two quantized fields share storage? [Reversible coding](hodge/FoldResults.md) of paired Linear fields for the analytic material with outgoing Split edges at 3, 7, 8 and 10 seconds used 1,571 bytes including the index, compared with 1,645 for independent coding and 1,654 for DEFLATE. All three approaches recovered the same normal records. A simpler three-mode format tied the four-mode format on every selected visit. At 14 and 16 seconds both formats lost to DEFLATE. These costs cover normal maps for a single synthetic patch.

In a [retrospective comparison](hodge/DecoderResults.md), the two methods produced exactly the same 476 bytes in 116 of 162 cases. In 26 of those 116 cases, reading the same bytes with a different geometric rule changed the normals. The spherical rule lowered endpoint error but raised error in the signed response in all 26. The decoder knows which rule to apply. The differences were small and we did not test their visibility.

We then [shaded the two branches](hodge/PairLightResults.md) with the same roughness maps before and after normal compression. At eight seconds, coding the mean and half difference reduced RMS error in the signed light response by 40.45% to 43.21% across four combinations of lamp group and sampling area for the analytic material. With the fitted neural material, response error also fell in all four comparisons, but endpoint error rose in all four. At twelve seconds the two coding methods tied. Each comparison uses its own material before compression as the reference. The lighting probe has no perceptual calibration.

With [BC5 texture blocks](hodge/BlockResults.md) the same comparison failed at the original placement. For the analytic stamp at eight seconds, mean and half difference reduced the response error in three of four conditions. Under in-plane lamps with a 5 mm footprint, RMS error rose by 0.00000233. Moving the patch within the block grid reversed this last comparison at 12 of 16 placements. All 12 passed the four conditions. The physical sites, roughness and 672-byte budget per pair stayed fixed.

The [edge weighting control](hodge/PadResults.md) separates two effects of moving the texture. Neighbours change, and copied samples can influence the palette. At the original corner each block repeats every real sample equally, so removing copies from the objective leaves its minimizer unchanged in exact arithmetic. Other placements can give the same samples unequal weights. Ignoring copies changed decoded values at ten placements. None of the 64 lighting comparisons switched direction. Both signs remained at 5 mm under in-plane lamps. Duplicate weighting alone cannot explain that reversal.

[Products of neighbouring errors](hodge/CoherenceResults.md) accounted for all four switches from a centre win to a footprint loss. All occurred under in-plane lighting, three on the analytic material and one on the table. The neural material showed none. In each reversal, changing only the weights on individual squared errors preserved the centre winner. Adding products within each block reversed it. The products between blocks were unnecessary for those switches. This calculation describes the error on a single synthetic patch.

[Choosing indices from averaged normal changes](hodge/RefineResults.md) reduced lighting error over a 5 mm footprint in 85 of 96 comparisons with the original encoding. Centre error increased in 71 of those wins. No lamps entered the choice and storage remained 672 bytes. The control using only individual squared errors kept all original indices across 48 payloads, so the two baselines coincide. These placements reuse one stamp and do not measure perceived detail.

[Keeping every encoded byte fixed](hodge/WidthResults.md), we varied the side of the square measurement footprint continuously. Of the 85 wins at 5 mm, 76 held throughout 4–6 mm and only 14 held throughout 0–10 mm. At the original analytic placement both light groups favoured the refinement throughout 4–6 mm. Under in-plane lights it lost again beyond approximately 9.82 mm. The calculation uses exact quartics for the stored light intensities under bilinear interpolation. The [compression research note](article/Footprint.md) connects the lighting reversals to the local geometric update and its precedents.

With a [uniform lamp on a hemisphere](normal-geometry/HorizonResults.md), the 5 mm refinement reduced mean squared diffuse response error for the upward hemisphere but increased it for the downward hemisphere. The predeclared interval included zero. The two opposite measurements independently rule out a universal win. The downward case admits directions below the surface without occlusion. This is a mathematical control on one synthetic stamp.

A [restricted follow-up](normal-geometry/TiltResults.md) varied the hemisphere axis continuously from the equator to the pole. At 5 mm the numerical upper bound on the error difference remained negative after accounting for angles between 16,385 samples. At the centre sample, an upward axis gave higher error under refinement. The restriction applies to the distribution axis. A tilted hemisphere can include lamps below the plane.

An [integer audit](normal-geometry/IntegerResults.md) started from the archived binary normals and enclosed the largest gap over the same domain. At 5 mm its upper limit was −0.00514756 millionths of mean squared error. At the centre the lower limit was +0.03279037 millionths. The rounding bounds apply from the stored triplets onward. They leave the generation of the stamp and the perceptual importance of the difference untested.

![Bounds on the largest gap at the centre and at 5 mm.](normal-geometry/integer.svg)

A running simulation may have only one of the two histories. In the [single-history test](hodge/VisitPlan.md), each branch predicted its next map from its own previous reconstruction. We moved the second recording from three to seven seconds. A preview control displayed the same intermediate map but discarded its predictor update.

In the [recording experiment](hodge/VisitResults.md), changing the second observation shifted the analytic stamp response at eight seconds by 0.0015657 RMS when the predictor kept that update. Discarding the update removed the schedule gap. At fourteen seconds, however, both preview schedules produced the same false response of 0.0046571 RMS on a fully cleared field. An exact reset removed this error while retaining the earlier schedule dependence. All results concern decoded normals on one synthetic trajectory.

#### Does fixing an endpoint preserve the effect of the stamp?

When the whole field is clear, a single reset suffices. During drying, a site can be clear on just one branch. We [stored a flag](hodge/PolePlan.md) for each originally vertical normal and restored those normals only for display. A vertical normal need not imply a dry site.

The distinction between endpoint and response errors matters here. Let e and f be the decoded normals minus their originals on the two branches at one site. If we remove e alone, squared error in the response changes by 2 e·f − ‖e‖². An improvement in one endpoint can remove a cancellation between errors. A [two-site construction](hodge/PoleWitness.md) gives identical bytes and flags for cases with opposite signs.

On the [synthetic stamp](hodge/PoleResults.md), the exact correction reduced response RMS by 19.70% across the field. It lowered endpoint error at all 30 sites where only one branch was flagged, yet increased response error at 14 of them. The 72 sites with both branches flagged accounted for 97.81% of the reduction in mean squared response error. These numbers describe the analytic material at eight seconds with the Early schedule and Commit rule. The flags cost an additional 112 bytes per branch for four observations.

Even the [lengths of the two errors](hodge/ErrorCircle.md) can match across cases with opposite signs. The missing quantity is their dot product. If the other decoded normal is m and its unknown original is at distance r, then m·f = r²/2 because both normals are unit vectors. For 0 < r < 2, the possible originals under this constraint form a circle. We [compared three upper bounds](hodge/CirclePlan.md) on the field-wide error change. The first used the sum of squared error lengths on the unflagged sides of single flags. The second kept each length at its site. The third also used the circle constraint.

The [simplest bound](hodge/CircleResults.md) established all 60 improvements in mean squared response error across 96 comparisons. The other 36 tied. The unit sphere tightened the bounds without changing any field-wide decision. In the primary comparison it resolved none of the 30 local signs where only one branch was flagged. The benefit at sites where both branches were flagged outweighed even the largest possible penalty allowed by the pooled bound elsewhere. These calculations require information about uncompressed errors.

#### How a registration error can change the winner

In the stamp replay, [exchanging two neighbouring reference records](hodge/Swap.md) could change which 214-byte code won even when the film readings matched on both branches at all nine visits. We tested 145 exchanges within two-by-two tiles, keeping both slope components together. On the analytic material at twelve seconds with outgoing edges, Direct overtook Split in seven cases and Cosine in one. No single exchange reversed both decisions. Checking the film readings alone would miss all eight changes of winner.

When the recorded reference is the exact input to a deterministic compressor, we can [check whether it reproduces the stored bytes](hodge/Replay.md). At twelve seconds, requiring all three streams to match ruled out all eight changes of winner. It left 102 exchanges unresolved because the input slopes were identical. An independent measurement has no obligation to reproduce the prediction. Screening such measurements by agreement would risk excluding genuine errors.

## 4. Interpretation and limits

Two stages pulled in different directions. The higher weight reduced drift in thickness and increased it slightly in rime. Applying reference coverage to the resulting frost signal amplified the relative increase in drift for continuous frost (from 0.82% to 2.94%) and reduced it for eight-bit frost (from 21.58% to 17.11%). Each percentage uses its own lower-weight baseline. Even after fixing each predictor’s frost values and coverage, [changing where the roughness curve steepens](spill/HingeResults.md) can reverse the ranking.

Three comparisons call for different controls.

* **Stability.** Change the update schedule while keeping the two histories fixed. On the pond pairs, drift had already increased in the frost input to the shader on the full set. Moving only the rounding threshold reversed the comparison for frost, roughness and normals together over 34.53% of the offset range.
* **Accuracy.** Compare both schedules to the same reference. The higher weight reduced thickness drift by 7.9% while increasing mean absolute error in the thickness contrast by 0.079%. That error remained 5.09 times the uncorrected solver’s. With the [frost inputs held fixed](penalties/Choice.md), a fitted table better reproduced roughness changes and a network better reproduced normal vector changes.
* **Memory.** Hold the observations and scoring target fixed while changing which histories are saved. In the stamp experiment, the two-history rule improved every primary comparison with the analytic material and lost every one with the network. This is a decision about how to use the saved states. It does not measure the effect of update timing.

In a [separate synthetic contact check](contact/Evidence.md), the object lifted between seconds 3 and 4. A capacity limit evicted its record at second 6. The measured difference between a hit and a miss fell below resolution only between seconds 8 and 9. In a second version, adding 0.04 mm to both levels from eviction onward changed all seven remaining readings in each branch while leaving every signed difference intact. A test of action memory needs the two levels, the contact observations and the storage log alongside the signed response.

[Rounding the hit and miss heights](contact/ResolutionResults.md) gave the original decision in all 45 combinations of spacing and observation window. Two matches concealed ambiguity. At 16 µm spacing, the readings through second 12 were compatible with loss between seconds 8 and 9, loss between 9 and 10, or right censoring. The planned four-micrometre test uniquely recovered the original bracket. All windows reused one invented trace.

A [continuous-time check](contact/Between.md) asks what can happen between observations. Given only two exact zeros one second apart and a response bounded in rate by K µm/s, the largest compatible magnitude is K/2 µm. At K = 20 this just meets the 10 µm threshold. At K = 24 a hidden excursion is possible. These illustrative upper bounds cannot be inferred from quiet readings.

The pond, exposure, windshield and contact studies answer different questions. Their separate synthetic samples cannot establish end-to-end performance. A [separate recurrent correction](transition/README.md) improved rime but increased weather-order error on 128 development pairs. We retain the physical solver and the fitted material as controls. No result here establishes a learned advantage in a game, transfer to natural ice or a perceptible difference in motion.

The reference determines which changes count as errors. A material can faithfully render a change that the solver should never have introduced. Conversely, sequential lighting can make a changing surface look tilted even when it is flat. We examine both effects and the limits of the available field and laboratory observations in [the measurement checks](Appendices.md#e-measurement).

Even with correct registration, unknown lamp strengths can hide a change in direction. At one [invented diffuse site](staf/TwoVisits.md), six lamps gave identical measurements for changes of 19.47° and 22.00° between visits. Each explanation used its own gains, constant over time. A [third independent state](staf/ThreeVisits.md) allowed any four of these lamps to recover all three directions exactly. When the third state nearly repeated the first, the two explanations could fit arbitrarily close readings despite the difference in angles. A new visit helps only to the extent that its signal can be distinguished at the available precision.

A successful fit to a recorded trajectory can still tell us little about what to remember. In [six laboratory frost records](frost-line/OrderResults.md), one blend of two spectra per file could rise and fall once at both tested allowances. The recorded means admitted many possible peak times at the wider allowance. Only eight of 346 visits shared a reported mean temperature with another visit in the same file. The six tables do not pair each spectrum with a measured frost thickness. We therefore cannot determine whether the blend tracked thickness or which additional state a predictor would need.

On the 340 visits after each file’s initial observation, [separating recent warming from other visits](frost-line/TrendResults.md) reduced the smallest possible upper bound on reflectance change per degree in all six records at the common allowance. Only two files improved more than every circular shift of the warming flag. At the file-specific allowances one file still had incompatible readings at the same temperature and flag. These are retrospective fits with separate functions per band. They do not establish a forecasting benefit.

[When a reading disappears](article/TimeGaps.md), the remaining observations can acquire different flags even if the actual weather stays fixed. The [omission protocol](frost-line/SkipPlan.md) compares saved and recomputed flags on exactly the same retained visits. At the common allowance, [322 of 334 single omissions](frost-line/SkipResults.md) preserved the original temperature-only limit. None of those 322 erased the warming advantage. In three records the shortest gaps that erased it while preserving the limit spanned 8, 8 and 18 readings. No permitted subset of omissions did so in the remaining three.

A reconstructed starting state can already contain evidence from the future. In [a snow tomography study](https://doi.org/10.5194/essd-18-2875-2026), the investigators registered each detailed scan using a subsequent scan and segmented the series jointly. We would use those masks for retrospective geometry unless we could establish what was available at forecast time. In a [binary smoothing example](availability/Smoothing.md), two uniform choices for the later labels give identical vertical normals at an earlier time. Mixed choices tilt the normal in opposite directions. Checking the two output normals alone misses that dependence.

The measurement window mattered even under simultaneous lighting. In [one synthetic ice comparison](acquisition/ShutterResults.md), a 120-second exposure reduced the measured error against an instantaneous continuous-frost target by about 8.1% with either material. It increased the error against the instantaneous eight-bit target. Averaging across frost code transitions changed the measurement while the solver and material stayed fixed.

What counts as a better measurement depends on the target. In a [replication with a common closing time](acquisition/TrailingResults.md), a 120-second exposure estimated the instantaneous analytic response more closely than a 90-second exposure (RMS × 1,000 fell from 0.05810 to 0.01040). Against the continuous response averaged over each matching exposure, error instead rose from 0.02900 to 0.05062. Rounding partly cancelled the change over time at 120 seconds. The analytic direction was known in advance. The neural material showed the same reversal on the same pair. We therefore distinguish accuracy at an instant from accuracy over a camera exposure.

In [12 additional pairs with different weather durations](acquisition/WindowResults.md), only one repeated this reversal for the interaction between weather order and update schedule. Two reversed in the other direction. Pooling the errors of the four images before subtraction gave the original reversal on two different pairs. On the one pair that repeated the original interaction result, pooled image error favoured the opposite exposure for each target. Both materials gave the same rankings throughout this synthetic grid. A smaller error across images alone cannot establish better recovery of the weather effect.

A decisive test needs independent material measurements, verified correspondence during camera motion and observations of real contact. The [prospective protocol](PROTOCOL.md) compares ordinary, fitted and learned shading at the same physical state before varying the state predictor. If ordinary shading matches the learned material on held-out lights, motion and blind comparisons, the neural component has no demonstrated benefit. The [supplement](SUPPLEMENT.md) records failures, coverage and contact checks, source limitations and the remaining measurements.

In a [retrospective compression test](snow-code/Results.md), one angular curve with a separate offset and gain for each of nine snow sweeps could reproduce all 63 red reflectances within 2%. The half-precision table took 46 bytes with 1.825% maximum relative error, compared with 126 bytes and 0.030% for direct storage. At 1%, even exact arithmetic could not fit one shared curve. Separate curves for the three specimens worked in exact arithmetic, but our rounding choice missed the target for one specimen. This measures representation at the sampled angles only. In a [finite search](snow-code/LatticeResults.md), changing gains and curve values alone could not correct that miss. Changing the stored baselines as well let all three specimens meet 1% in 66 bytes total. The worst error was 0.999976% under exact decoding. A [rounding bound](snow-code/Decode.md) preserves the 1% guarantee when binary16 inputs are decoded with one correctly rounded binary32 multiply-add.

## Reproducibility

The [counts of reused inputs](DATA.md) distinguish histories from decisions. For example, the 3,120 fitted stamp decisions reduce to 432 combinations of shader, event and feasible set on one surface. Within each combination all recorded outputs agree. We retain the original weighting by probe observation.

Run `python -B reproduce.py` in the [documented environment](README.md). The [public data notes](DATA.md) identify the synthetic inputs, reference calculations and reused groups. The complete release includes the negative comparisons and the [numerical reports](penalties/weather.txt). All studies are exploratory.
