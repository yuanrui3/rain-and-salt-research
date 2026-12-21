# Does a steadier ice prediction yield steadier shading?

Rain & Salt Research · Working paper · 20 December 2026

[Supplementary experiments and limitations](SUPPLEMENT.md) · [Data and code](DATA.md) · [Reproduction](README.md) · [Prospective evaluation](PROTOCOL.md)

## Abstract

When a game advances through a storm in two steps, should it matter when the first step ends? We reverse the order of two weather events and track the resulting difference in ice thickness through a common stretch of weather. We call the change in this contrast between schedules drift. Does reducing thickness drift also reduce drift in shading?

On 164 previously inspected synthetic storm pairs, increasing the weight on the interaction between weather order and update timing reduced drift in the predicted thickness contrast by 7.9%. Its error against a common reference rose slightly. An uncorrected solver estimated the contrast more accurately than all six learned corrections. For the fitted neural material with reference coverage, drift in roughness and normals rose by 16.5% and 18.1% with eight-bit frost and by 3.1% and 3.3% with continuous frost. Only 12 pairs showed all three changes together with eight-bit frost. Removing one pair from scoring reversed both continuous increases. Refitting after each omission reversed at least one eight-bit shading comparison in 38 of 164 deletions. In a separate sensitivity check, moving one bend in an increasing roughness curve reversed which fit was steadier on all 164 pairs taken together.

In a separate synthetic stamp experiment, averaging the responses of two possible drying histories reduced worst-case normal error with the exact material but increased it with the network at all 13 primary probe positions. These represented four distinct sets of histories. The largest increase in root mean square error was 9.01 × 10⁻⁷. We recommend testing stability, accuracy and the memory decision separately. We measured no perceptual outcomes.

## 1. The problem

Imagine two ponds after the same final hour of weather. One received rain before a cold spell. The other received the same events in reverse. A model that always predicts their average thickness will erase any difference. A model that adds the same error to both ponds will preserve the difference exactly. A third model could give a different answer just because the player paused halfway through the hour.

We ask whether training a model to preserve the effect of weather order across update schedules also preserves that effect in shading. The distinction matters when the engine stores a physical state between visits. Two thickness predictions can shift together, preserving their difference, while only one crosses a threshold in the stored frost map. The change then reaches the shading normal even though the thickness difference is unchanged.

We replay each weather history twice, moving one numerical update within an otherwise identical weather block. We compare the wet-first and dry-first predictions at the same surface coordinates, first in physical state and then in material properties. We also remove individual storms from scoring and training to check how much the result depends on particular histories. A separate [return example](Appendices.md#what-must-survive-a-time-skip) shows why changing when the player acts is a different experiment.

For example, [opening a passage](spill/GateResults.md) just after a flood can leave a bank drier than opening it beforehand. Even the final geometry and the full water level history can agree. Replaying this synthetic example from water levels requires the opening time or equivalent information about past access. Moving a purely numerical update should preserve the physical experiment.

In a [terrain sensitivity check](spill/DatumResults.md), counting contact at exactly the water level gave an effect of opening time in 5 of 360 histories. Requiring positive depth gave 59. A later wetting can erase an earlier difference, so stricter contact can leave more differences intact. Just three histories retained an effect across every allowed perturbation of the bank and wall heights. The comparison fixes water levels and omits travel time.

### Relation to prior work

[Dorsey, Pedersen and Hanrahan](https://graphics.cs.yale.edu/sites/default/files/dorsey_flow.pdf) stored absorbed water and deposits in surface maps. [Günther, Rohmer and Grosch](https://www2.in.tu-clausthal.de/~cgstore/publications/old/MaterialAging.pdf) computed shading detail from evolving material amounts. [Liu and Ritschel](https://arxiv.org/html/2410.07128v1) fit a continuous appearance process to a visual exemplar. Their temporal coherence and integration tests motivate a further question. At the same surface location, does the effect of changing an earlier event survive a different update schedule?

Consistency under subdivision also has direct precedents. [Deep-OSG](https://arxiv.org/abs/2302.03358) learns variable-time solution operators. [4DGS-JEPA, equation 24](https://arxiv.org/html/2609.25036v1) compares a direct prediction with successive predictions along the same ordered actions. Our [comparison](scope/README.md) crosses two histories with two schedules and follows the resulting signed differences through material evaluation. We make no priority claim for the composition rule.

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

The higher weight reduced thickness drift relative to both weighting controls. Its thickness response error rose slightly against the lower weight and fell slightly against the scaled control. Both directions persisted with the two-second reference. Roughness response error decreased, while normal response error and both material endpoint errors increased. The correction failed the [joint decision rule](penalties/README.md). The coarse physical solver had lower thickness response error than all six fits. Its zero material drift under byte rounding coexisted with nonzero shading errors.

**Why did the uncorrected solver show zero material drift?** In a [branch-by-branch replay](visibility/Results.md), reversing the two steps changed both thickness and rime in six of 328 histories. All six changed continuous frost, but every affected history had zero reference coverage weight and an unchanged frost byte. Either mechanism alone hid the change. Only with continuous frost and a fully open coverage gate did both materials show drift above 10⁻¹². This diagnostic explains why stable shading alone cannot establish stable physical predictions.

**How much depended on rounding?** With eight-bit frost, the higher weight increased roughness drift by 16.55% and normal drift by 18.06%. A [follow-up](penalties/Precision.md) removed only the rounding of predicted frost. Both increases persisted at 3.12% and 3.34%. The absolute differences between weights were 10.54 and 9.97 times as large with rounding. Those factors describe the increase between fits. These exploratory results do not establish which storage precision looks better.

**What if coverage also comes from the prediction?** When we [calculated coverage from predicted thickness](coverage/Results.md) on the same pairs, the higher weight increased roughness drift by 16.34% and normal drift by 17.84% with the neural material. The analytic material also showed both increases. This sensitivity check kept the target fixed and used the original eight-bit frost predictions.

**Did all three changes occur together?** A [pairwise analysis](penalties/Concentration.md) found lower thickness drift alongside higher roughness and normal drift in 12 of 164 pairs with eight-bit frost and 26 of 164 with continuous frost. With eight-bit frost the pooled directions survived every single-pair and whole-fold omission. With continuous frost, omitting the same single pair from scoring reversed both material increases. We kept the pair in the results. These omissions held predictions fixed.

**What if the omitted storm had never entered training?** Each pair also helped fit the corrections for three other folds. In a [retrospective audit](deletion/Results.md), we removed one pair at a time from training as well as scoring. We kept the same 163 scored pairs and fold assignments in both comparisons. With eight-bit frost the three pooled directions then survived 126 of 164 deletions. Thickness drift still fell in every case, but roughness drift reversed in 36 and normal drift in 27, with 25 reversals in common. With continuous frost the joint pattern survived 162 of 164 deletions. The two exceptions were pairs 30 and 106. Each removal reversed both material changes. These overlapping deletions measure sensitivity to the training sample. They cannot estimate the frequency of reversal on new storms.

**Which storms changed the comparison?** Only three of the 38 eight-bit failures involved a pair that itself showed lower thickness drift and higher drift in both material channels. Checking just the 12 individual examples would have missed the other 35 failures. In the [same analysis with continuous frost](deletion/Overlap.md), one of the two failures involved an individual example. A storm’s own prediction comes from a fit that excluded its fold. Removing it from training can change predictions in the other three folds.

**What if the largest drifts matter most?** [Averaging the k largest pair magnitudes](penalties/TailResults.md) separately for each fit preserved all five pooled directions when k included all 164 pairs. The higher weight increased the single worst thickness drift despite lowering pooled RMS. For eight-bit roughness the maximum tied, and the higher weight reduced the average of the worst two through eight. For eight-bit normals and both continuous material channels, no nondecreasing convex loss on the pair magnitudes favoured the higher weight on this fixed set. Removing a storm changes the set and can still reverse the comparison.

An [independent check from pooled and omitted RMS values](penalties/Archive.md) recovers all 818 nonzero directions out of 820 comparisons. The two tied maxima remain unresolved at the precision allowed by that check.

**Where did the drift increase start?** The [material inputs](penalties/Path.md) already carried it. Although thickness drift fell, rime drift rose by 0.30%. With all pairs included, drift in the frost signal rose by 0.82% before rounding and 21.58% after rounding. Omitting pair 30 reversed the continuous change at the input to the network. Both shading measures followed the direction of the frost input in all four comparisons. The base roughness term alone showed the same directions.

**Would a different roughness curve change the ranking?** With all 164 pairs, the higher weight gave more drift for every [quadratic response in the tested family](spill/RankingResults.md), even when the 16 sites used different fixed curves. This held with continuous and eight-bit frost. After removing pair 30 from scoring alone, two increasing curves gave opposite rankings with continuous frost. The higher weight still gave more drift throughout the family with eight-bit frost. We kept coverage fixed and varied only the conversion from frost to roughness.

**Can one change of slope overturn the full-sample result?** Yes. [Moving the bend](spill/HingeResults.md) between frost fractions near 0.401469 and 0.501761 while keeping the slopes at 0.18 and 0.66 changed higher-minus-lower RMS drift from +60.81 to −68.01 millionths of a roughness unit. Both comparisons used continuous frost from the same 164 storm pairs. Eight-bit inputs also allowed opposite rankings, although the higher weight always gave more drift when the second slope was at most the first. The reversal survived [smoothing both bends](spill/HingeResults.md#does-the-reversal-require-a-sharp-corner). We selected these examples to test a universal ordering. Their visibility remains untested.

![Two increasing roughness curves. The higher training weight raises drift at the earlier bend and lowers it at the later bend.](spill/hinge.svg)

**Did the change survive lighting?** We first scored each lamp separately and averaged the squared drifts and errors within two groups. With eight-bit frost, [RMS drift in the light response](area-average/StormResults.md) rose by 17.71% under eight planar lamps and 15.65% under four off-plane lamps. Error against the fixed synthetic reference rose in both groups. Ten of the twelve individual directions showed more drift. Averaging intensity over the 16 registered sites retained most of the increase.

We then [averaged the light signals before scoring](area-average/JointResults.md#does-averaging-the-lamps-change-which-model-is-more-accurate), keeping the same predictions and equal lamp weights. Drift still rose in both groups. The accuracy ranking changed only for the four off-plane lamps. There, the higher training weight brought the average of the early and late predictions closer to the target by enough to offset their greater disagreement. The choice of lighting measurement can therefore change which prediction appears more accurate.

The storms responsible for this result changed with precision. Pair 30 more than accounted for the net increase in squared frost drift before rounding. After rounding it contributed nothing to the increase. [Timing, refitting and contributions by storm](Appendices.md#b-sensitivity)

**Does the eight-bit result depend on the rounding convention?** We held the predictions and coverage fixed. For predicted frost in code units x we used floor(x + u), with one offset u between zero inclusive and one exclusive for every surface, solver schedule and fit. The original rule uses u = 1/2. At that setting the higher penalty increased drift for frost, roughness and shading normal. Across the [full range](offset-sweep/Results.md), all three increased together over 40.33% of offsets and decreased together over 34.53%. The remainder contained mixed signs or ties. These percentages measure sensitivity to the numerical convention on the same synthetic predictions.

![The three drifts increase together for 40.33% of offsets and decrease together for 34.53%. Excluding pair 30 from scoring changes the shares to 38.32% and 41.91%.](offset-sweep/share.svg)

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

Four-fold regression with initial temperature, weather and an order flag predicted a positive interaction on every night under two-second replay. Adding a four-bit arrival frost reading cut mean absolute interaction error from 0.3014 to 0.1906 on the unitless frost scale. It recovered 14 of 22 negative signs but lost 21 of 486 positive signs, including four predictions of zero. The order flag already allowed reconstruction of the weather sequence. The additional reading helped this predictor, without establishing a minimum memory requirement.

On the 508 nights with a resolved sign, adding the frost reading yielded seven fewer correct signs. [Overall accuracy](chronology/Accuracy.md) fell from 486/508 to 479/508. With equal weight per sign, the reading raised balanced accuracy from 50.00% to 79.66%. The ten-second comparison also lost seven correct signs overall. All 512 nights contributed to the error estimates, including the four whose reference signs were unresolved.

An error shared by both action responses can disappear in the interaction. For each night we counted the smaller absolute response error if both errors had the same sign, and zero otherwise. At two seconds this [overlap](article/Action.md) rose from 0.017988 to 0.020264 with the extra reading, even as mean absolute response error fell from 0.168704 to 0.115585. We saw the same pattern at ten seconds on the same nights. This retrospective check shows why we retain each response alongside the interaction.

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

Even with perfect alignment, the area being compared mattered. When we averaged only the reference over a centred 5 mm square, the network beat the table on both channels at both active times. When we [averaged predictions and reference over the same square](area-average/Results.md), the table won all four. Its lead held at every matched width from 0 to 10 mm. These measurements average material components before lighting. They cannot establish how the surface would look in a photograph.

We then [shaded the sites before averaging](area-average/LitResults.md). The same reversal appeared in all four comparisons of two light groups at two times and in 19 of 24 individual light and time pairs. Both models were much less accurate when only the reference was averaged. Their mean squared errors were about 493 to 1,694 times the matched errors. These probes use a synthetic light response and the same surface throughout.

A lower mean error in all four comparisons need not imply a single offset at which a method wins all four together. [How the distribution of shifts affects the ranking](Appendices.md#d-registration)

### 3.5 What should still be there when the viewer returns?

**Unchanged surface.** A shading test that compares only adjacent frames can miss a change made while a point is out of view. We [followed 216 points through two turns](motion/ReturnResults.md) of a synthetic sphere. One control reversed the tangent components of each shading normal whenever the point re-entered the accepted viewing range. All 2,016 adjacent comparisons indicated stability. Across all 278 gaps the normals changed, by 11.09° on average. Checking only the same pose one turn later also had a blind spot. A sliding pattern passed all 216 return comparisons despite changing by 7.34° on average between adjacent views. Both directions of rotation gave the same summary. These angles refer to the object frame.

**Changing surface.** We returned to the stamp at twelve seconds, this time withholding the amount of drying since eight seconds. We supplied both starting fields and both current wet-area maps over all 221 sites. The target was the remaining stamped minus unstamped film thickness at each site. The maps [uniquely determined the target in just 1 of 97 uniform drying cases](contact/ReturnResults.md). One exact depth measurement at the initially deepest stamped site resolved all 97 because it remained wet throughout the tested range.

With [independent drying on the two sides](contact/ZoneResults.md), a single depth reading no longer sufficed. Even supplying both exact surface totals alongside the maps left two of eight mask regions ambiguous for continuous losses. The integer grid detected only one. The largest continuous separation between indistinguishable signed fields was 0.063469 mm RMS. Any deterministic answer must therefore miss by at least 0.031734 mm RMS in one of the two cases attaining that separation. One depth measurement in each zone resolved every case under this loss model.

**Does hidden depth matter for appearance?** We [tested eight distinct pairs](contact/AppearanceResults.md) selected for physical ambiguity. For each pair the best prediction shared by both histories is the midpoint of their true signed material responses under squared error. With exact film maps, the network and a fitted table each beat that midpoint on all eight pairs for both roughness and normal vectors. A linear roughness model beat its own averaged prediction on all eight but beat the target midpoint on only one. A more responsive model can still have too much bias to exploit the additional information. The [roughness formula](contact/RoughnessBound.md) guarantees that at least 0.276 times the physical RMS separation survives numerically in this material when both masks match. This result concerns synthetic parameters on one surface. Pixel visibility remains untested.

**Is the full depth difference sufficient?** In all 40 original combinations of mask region and measurement choice, supplying the signed thickness field determined the signed roughness field. We then [restricted drying to sites wet in both branches](contact/CommonResults.md). Two histories agreed on both masks, both totals and every signed thickness value. Their signed roughness and normal responses differed by 0.001189 and 0.000517 RMS respectively. The linear base and repeated-input controls both gave zero separation. One additional wet depth in either drying zone resolved this example. The [minimum number of affine readings](contact/ProbeCount.md) depends on which zones can change the material response.

![Moving equal total loss from the upper right to the upper left changed the stamp's roughness effect at 43 sites while its depth effect stayed fixed everywhere.](contact/common.svg)

**Should a probe save both depths?** On that same surface, a [nine-site probe](contact/PositionResults.md) could be off by one centimetre horizontally. With errors up to 1/256 mm per reading, saving just the change in depth instead of the final depth reduced worst-case uncertainty about where drying occurred at five of 13 positions, tied at one and increased it at seven. Retaining both depths reduced that uncertainty relative to the change alone at all 13 positions. These are exact bounds under assumed errors on a synthetic film. The [same ordering holds for worst-case roughness error](contact/RiskResults.md) in these two comparisons at this error bound.

Why can different readings give equally good predictions? At +2 cm a moving probe could hide pairs of histories that a final depth reading distinguished. But every extra interval was too short to change the largest error. Combining [interval coverage](contact/CoverResults.md) with the [slope bound](contact/RiskSlope.md) settled the [last comparison](contact/LastInterval.md). Across six comparisons, four error bounds and 13 positions there were 150 ties and 162 strict orderings. The optimum permits any signed roughness map. A [single physical state](contact/Admissible.md) imposes an additional constraint.

**Must the predicted history explain the measurement?** We [reused the 260 probe observations](contact/AdmissibleResults.md) selected for maximum ambiguity in the allocation of drying. In the primary comparison with both depths and errors up to 1/256 mm, requiring a physical history raised worst-case roughness error slightly at all 13 positions. Also requiring that history to explain the readings added no error there. Across all settings, 56 observations admitted disconnected sets of histories. In 48 of 56, the second constraint raised the error by more than 10⁻⁹ RMS. In 16 two-point sets the predictor had to choose one extreme, doubling the error relative to the unrestricted map. These are observations selected for physical ambiguity, so the counts do not estimate how often a player would encounter such a choice.

**Which histories must survive another time skip?** For the [signed normal response](contact/ContinuationResults.md), the smallest and largest plausible drying allocations sufficed to attain the unrestricted worst-case optimum after each of six known events. A derivative bound covered the entire path, even when some sites dried completely. The control retaining only the feasible allocation closest to the middle of the range had higher error at all 13 primary probe positions. Its largest excess there was only 2.23 × 10⁻⁷ RMS. This result assumes a known analytic material and a known next event. It does not show that two histories suffice for arbitrary future observations.

**Does the two-history rule still help with a fitted shader?** [Averaging the two fitted responses](contact/TransferResults.md) increased the neural model’s worst-case error at all 13 primary positions, which represented four distinct sets of possible histories. The largest increase was 9.01 × 10⁻⁷ RMS. The fitted table improved at four positions and lost at nine. We kept the analytic reference fixed. With the network, averaging the two predictions moved the answer farther from the optimal centre in every primary group. The ordering also depended on the event. Under complete clearing both rules tied everywhere. This reversal concerns a fixed way of using extra information, with no evidence that the difference is visible. A [retrospective bound](contact/RecoveryScope.md) shows that a uniform signed response error no larger than 6.63 × 10⁻⁹ RMS at the three histories used in each comparison would preserve every primary win for the two-history rule at the 10⁻⁹ tolerance. This sufficient bound depends on the smallest analytic advantage.

The distinction matters for evaluation. On a fixed surface, reconnect observations across gaps and check the reference detail. On a changing surface, first establish what the measurements identify about the intervening change. We cannot infer a material error from a discrepancy the supplied observations leave unresolved.

## 4. Interpretation and limits

Two stages pulled in different directions. The higher weight reduced drift in thickness and increased it slightly in rime. Applying reference coverage to the resulting frost signal amplified the relative increase in drift for continuous frost (from 0.82% to 2.94%) and reduced it for eight-bit frost (from 21.58% to 17.11%). Each percentage uses its own lower-weight baseline. Even after fixing each predictor’s frost values and coverage, [changing where the roughness curve steepens](spill/HingeResults.md) can reverse the ranking.

Three comparisons call for different controls.

* **Stability.** Change the update schedule while keeping the two histories fixed. On the pond pairs, drift had already increased in the frost input to the shader on the full set. Moving only the rounding threshold reversed the comparison for frost, roughness and normals together over 34.53% of the offset range.
* **Accuracy.** Compare both schedules to the same reference. The higher weight reduced thickness drift by 7.9% while increasing mean absolute error in the thickness contrast by 0.079%. That error remained 5.09 times the uncorrected solver’s. With the [frost inputs held fixed](penalties/Choice.md), a fitted table better reproduced roughness changes and a network better reproduced normal vector changes.
* **Memory.** Hold the observations and scoring target fixed while changing which histories are saved. In the stamp experiment, the two-history rule improved every primary comparison with the analytic material and lost every one with the network. This is a decision about how to use the saved states. It does not measure the effect of update timing.

In a [separate synthetic contact check](contact/Evidence.md), the object lifted between seconds 3 and 4. A capacity limit evicted its record at second 6. The measured difference between a hit and a miss fell below resolution only between seconds 8 and 9. In a second version, adding 0.04 mm to both levels from eviction onward changed all seven remaining readings in each branch while leaving every signed difference intact. A test of action memory needs the two levels, the contact observations and the storage log alongside the signed response.

The pond, exposure, windshield and contact studies answer different questions. Their separate synthetic samples cannot establish end-to-end performance. A [separate recurrent correction](transition/README.md) improved rime but increased weather-order error on 128 development pairs. We retain the physical solver and the fitted material as controls. No result here establishes a learned advantage in a game, transfer to natural ice or a perceptible difference in motion.

The reference determines which changes count as errors. A material can faithfully render a change that the solver should never have introduced. Conversely, sequential lighting can make a changing surface look tilted even when it is flat. We examine both effects and the limits of the available field and laboratory observations in [the measurement checks](Appendices.md#e-measurement).

A reconstructed starting state can already contain evidence from the future. In [a snow tomography study](https://doi.org/10.5194/essd-18-2875-2026), the investigators registered each detailed scan using a subsequent scan and segmented the series jointly. We would use those masks for retrospective geometry unless we could establish what was available at forecast time. In a [binary smoothing example](availability/Smoothing.md), two uniform choices for the later labels give identical vertical normals at an earlier time. Mixed choices tilt the normal in opposite directions. Checking the two output normals alone misses that dependence.

The measurement window mattered even under simultaneous lighting. In [one synthetic ice comparison](acquisition/ShutterResults.md), a 120-second exposure reduced the measured error against an instantaneous continuous-frost target by about 8.1% with either material. It increased the error against the instantaneous eight-bit target. Averaging across frost code transitions changed the measurement while the solver and material stayed fixed.

What counts as a better measurement depends on the target. In a [replication with a common closing time](acquisition/TrailingResults.md), a 120-second exposure estimated the instantaneous analytic response more closely than a 90-second exposure (RMS × 1,000 fell from 0.05810 to 0.01040). Against the continuous response averaged over each matching exposure, error instead rose from 0.02900 to 0.05062. Rounding partly cancelled the change over time at 120 seconds. The analytic direction was known in advance. The neural material showed the same reversal on the same pair. We therefore distinguish accuracy at an instant from accuracy over a camera exposure.

In [12 additional pairs with different weather durations](acquisition/WindowResults.md), only one repeated this reversal for the interaction between weather order and update schedule. Two reversed in the other direction. Pooling the errors of the four images before subtraction gave the original reversal on two different pairs. On the one pair that repeated the original interaction result, pooled image error favoured the opposite exposure for each target. Both materials gave the same rankings throughout this synthetic grid. A smaller error across images alone cannot establish better recovery of the weather effect.

A decisive test needs independent material measurements, verified correspondence during camera motion and observations of real contact. The [prospective protocol](PROTOCOL.md) compares ordinary, fitted and learned shading at the same physical state before varying the state predictor. If ordinary shading matches the learned material on held-out lights, motion and blind comparisons, the neural component has no demonstrated benefit. The [supplement](SUPPLEMENT.md) records failures, coverage and contact checks, source limitations and the remaining measurements.

## Reproducibility

The [counts of reused inputs](DATA.md) distinguish histories from decisions. For example, the 3,120 fitted stamp decisions reduce to 432 combinations of shader, event and feasible set on one surface. Within each combination all recorded outputs agree. We retain the original weighting by probe observation.

Run `python -B reproduce.py` in the [documented environment](README.md). The [public data notes](DATA.md) identify the synthetic inputs, reference calculations and reused groups. The complete release includes the negative comparisons and the [numerical reports](penalties/weather.txt). All studies are exploratory.
