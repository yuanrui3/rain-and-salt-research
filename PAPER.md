# Does a steadier ice prediction yield steadier shading?

Rain & Salt Research · Working paper · 20 December 2026

[Supplementary experiments and limitations](SUPPLEMENT.md) · [Data and code](DATA.md) · [Reproduction](README.md) · [Prospective evaluation](PROTOCOL.md)

## Abstract

A game may advance weather for hours between rendered frames. Does a model that preserves the effect of earlier weather on ice thickness also preserve its effect on surface appearance? We reverse two weather events and measure how their difference changes when the solver updates at a different time.

On 164 previously inspected synthetic storm pairs, increasing a training penalty reduced drift in the predicted thickness contrast by 7.9%. Its error against a common reference rose slightly. Drift in roughness and normals rose by 16.5% and 18.1% with eight-bit frost and by 3.1% and 3.3% with continuous frost. Only 12 pairs showed all three changes together with eight-bit frost. Removing one pair from scoring reversed both continuous increases. When we also refitted the corrections, at least one eight-bit shading result reversed in 38 of 164 deletions. Drift had already increased in the frost input to the shader on the full set. Moving only the rounding threshold reversed the comparison for frost, roughness and normals together over 34.53% of the offset range.

An uncorrected solver estimated the thickness contrast more accurately than all six learned corrections. In a separate test, a fitted table better reproduced roughness changes and a network better reproduced normal vector changes. On synthetic windshields a frost reading reduced error in the interaction between defrost and weather order but yielded seven fewer correct signs among 508 resolved nights. We recommend reporting physical and material stability alongside accuracy, including sensitivity to the storage convention. No perceptual advantage has been established.

## 1. The problem

Imagine two ponds after the same final hour of weather. One received rain before a cold spell. The other received the same events in reverse. A model that always predicts their average thickness will erase any difference. A model that adds the same error to both ponds will preserve the difference exactly. A third model could give a different answer just because the player paused halfway through the hour.

These are distinct errors. To separate them, we hold the initial state and forcing fixed within each history, then change the update schedule. We evaluate the same contrast first in physical state and then in material properties. Our main question is whether a training objective that improves the stability of the first contrast also improves the second. A storm contributes to its own score and to the fits used for other storms. We test how much that second role matters by removing the storm from both scoring and training. We also ask when past observations help recover the contrast and whether its consequences extend to an action.

### Relation to prior work

[Dorsey, Pedersen and Hanrahan](https://graphics.cs.yale.edu/sites/default/files/dorsey_flow.pdf) stored absorbed water and deposits in surface maps. [Günther, Rohmer and Grosch](https://www2.in.tu-clausthal.de/~cgstore/publications/old/MaterialAging.pdf) computed shading detail from evolving material amounts. [Liu and Ritschel](https://arxiv.org/html/2410.07128v1) fit a continuous appearance process to a visual exemplar. Their temporal coherence and integration tests motivate a further question. At the same surface location, does the effect of changing an earlier event survive a different update schedule?

Consistency under subdivision also has direct precedents. [Deep-OSG](https://arxiv.org/abs/2302.03358) learns variable-time solution operators. [4DGS-JEPA, equation 24](https://arxiv.org/html/2609.25036v1) compares a direct prediction with successive predictions along the same ordered actions. Our [comparison](scope/README.md) crosses two histories with two schedules and follows the resulting signed differences through material evaluation. We make no priority claim for the composition rule.

Two other tests help separate consistency from correctness. [Semigroup-JEPA, Appendix D.4](https://arxiv.org/html/2609.10464v1) changes the gravity supplied to a predictor to check whether it uses the conditioning signal. [Counterfactual Quotient Models](https://arxiv.org/abs/2608.22092) learn action differences from synchronized rollouts. Here an error shared by both histories cancels from the measured response, yet it can matter again when a nonlinear map converts state to frost.

Our contribution is a diagnostic for a simulation coupled to a material. Keeping histories and surface locations paired, we measure how changing the update schedule alters a signed response at successive stages, from physical state through stored frost to roughness and shading normals. We then ask which rankings survive uncertainty in the stored values or the locations being compared. We test these questions with existing physical and learned predictors. The experiments do not establish a new world model architecture.

## 2. Measuring a history effect

Let y be a scalar or vector at a fixed site. For weather order h and schedule s, write the prediction as y(h,s) and the reference as r(h). The same reference applies to both schedules. For the pond, define

    response(s) = y(wet first, s) − y(dry first, s)
    reference response = r(wet first) − r(dry first)
    drift = response(late) − response(early).

We report mean absolute error (MAE) at the endpoint, MAE of the signed response and root mean square (RMS) drift. We form signed differences before taking absolute values or Euclidean norms. For normal response error we measure the distance between two vector differences in a common tangent frame. We retain clear sites and use the same sites in both schedules.

### When does a stable state contrast stay stable?

Imagine both histories shift by the same amount under a later update. Their difference stays fixed. If one history lands on a steep part of the frost curve and the other is already saturated, the shifts can have different effects on appearance. In fact, a continuous map on a convex domain preserves every such zero-drift contrast exactly if and only if it is affine. The [derivation](penalties/Curvature.md) bounds output drift by two terms. One depends on drift in the full state contrast. The other depends on how far the states move, their separation and how quickly the slope changes.

On a [finite grid](penalties/Equal.md), 2,774 quadruples had exactly zero drift in the full state contrast. Among them, 1,876 had nonzero drift in continuous frost. Rounding created 40 additional cases and erased none. These counts include combinations that the solver can exclude, such as rime on a fully melted surface. They establish a mechanism without estimating its frequency in weather data.

The [pond solver itself](reachable/Results.md) produced this effect on one constructed weather pair. Changing the final 32 minutes from steps of 8 and 24 minutes to two equal steps shifted rime in both histories by exactly −529/703125. The heat and rime contrasts stayed fixed. Because the ice thicknesses differed, the continuous frost contrast changed by −5.99 × 10⁻⁶. Both material models registered a change with continuous frost. All readings rounded to the same byte, removing the drift. Reversing the two unequal steps also gave zero drift. That last comparison uses the reflected timing of our main experiment, so this example cannot explain its empirical results.

For the uncorrected cell we can [rule out that mechanism under reflected timing](reachable/Reflection.md). With constant forcing and two unequal steps exchanged, suppose the shorter step leaves some rime relaxation unfinished. If both thickness and rime contrasts stay exactly fixed, so must the frost contrast. With positive deposition and relaxation, two intervals of starting heat can give a nonzero shift in ice state. The rime shift distinguishes the intervals and the thickness shift identifies the starting heat within each. The training generator satisfies the rate condition. This implication concerns exact equality and makes no prediction about learned endpoint corrections.

With fixed rates, [a bound on continuous frost drift](reachable/Near.md) also covers small departures from equality. The corresponding guarantee fails for eight-bit frost. For two liquid starting states approaching the same rounding threshold, the drift in thickness contrast approaches zero and the rime contrast stays fixed. Continuous frost drift approaches zero from below, while the stored difference changes by one positive code. The vector solver reproduced this reversal down to an initial gap of 9.54 × 10⁻⁹ mm ice equivalent. The example gives no estimate of frequency or visibility.

In that narrowest floating-point example the [coverage weight](reachable/Material.md) was only 0.000443. The one-code jump produced about 7 × 10⁻⁷ RMS roughness drift with either material. Opening the mask raised that to 0.00158. Coverage therefore matters when interpreting the size of the shading drift.

### Matched physical updates

The [synthetic pond model](transition/cell.py) tracks signed heat H in millimetres of ice equivalent and a rime fraction between zero and one. Within a constant weather block, the continuous model obeys H′ = a − b max(H, 0). Ice thickness is max(−H, 0). Wind exposure, radiation, air and water temperature and precipitation enter the coefficients. While ice persists, rime relaxes toward a weather-dependent deposit level. Complete melt clears it. This model supplies a controlled numerical reference and has no field calibration.

The [primary comparison](penalties/Plan.md) used 164 eligible pairs from 512 previously examined synthetic pond pairs. After the weather blocks changed order, each branch entered a common block at its own ten-second reference state. The common block lasted 24, 32, 40, 48 or 56 minutes. Two coarse physical steps placed the intermediate update eight minutes after the start or eight minutes before the end. There were no new observations. This design tests preservation of an existing state difference. The model does not have to infer that difference from raw weather.

A terminal ridge regression corrected heat and rime once, after the two steps. It received the midpoint state, remaining weather block and coarse endpoint. The predictors used 15 standardized inputs, an intercept and 96 fixed nonlinear features. Four folds kept both weather orders and schedules together, and each excluded pair was scored once. Cross-fitting limits direct reuse within a fit. It cannot undo earlier examination of these histories.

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

**What if the histories update at different times?** We [changed only the pairing of the existing predictions](schedule-pairs/Results.md). Each history still used each checkpoint half the time. The thickness response error for the higher interaction weight minus the lower one went from +0.000001284 mm under matched timing to −0.000010818 mm under independent timing. Both errors rose, with a larger increase for the lower weight. The two-second reference gave the same reversal. Switching only storm 153 to opposite timing also reversed the ordering. The coarse solver retained smaller errors than the higher weight on every measure for every subset of such switches. This sensitivity concerns how the histories are compared. The original drift measures and failed joint decision remain unchanged.

**How much depended on rounding?** With eight-bit frost, the higher weight increased roughness drift by 16.55% and normal drift by 18.06%. A [follow-up](penalties/Precision.md) removed only the rounding of predicted frost. Both increases persisted at 3.12% and 3.34%. The absolute differences between weights were 10.54 and 9.97 times as large with rounding. Those factors describe the increase between fits. These exploratory results do not establish which storage precision looks better.

**Did all three changes occur together?** A [pairwise analysis](penalties/Concentration.md) found lower thickness drift alongside higher roughness and normal drift in 12 of 164 pairs with eight-bit frost and 26 of 164 with continuous frost. With eight-bit frost the pooled directions survived every single-pair and whole-fold omission. With continuous frost, omitting the same single pair from scoring reversed both material increases. We kept the pair in the results. These omissions held predictions fixed.

**What if the omitted storm had never entered training?** Each pair also helped fit the corrections for three other folds. In a [retrospective audit](deletion/Results.md), we removed one pair at a time from training as well as scoring. We kept the same 163 scored pairs and fold assignments in both comparisons. With eight-bit frost the three pooled directions then survived 126 of 164 deletions. Thickness drift still fell in every case, but roughness drift reversed in 36 and normal drift in 27, with 25 reversals in common. With continuous frost the joint pattern survived 162 of 164 deletions. The two exceptions were pairs 30 and 106. Each removal reversed both material changes. These overlapping deletions measure sensitivity to the training sample. They cannot estimate the frequency of reversal on new storms.

![Refitting changed the sign of 36 roughness comparisons and 27 normal comparisons with eight-bit frost. It changed one of each with continuous frost.](deletion/deletion.svg)

![Of the 67 pairs with lower thickness drift, 47 tied on both material drifts with eight-bit frost. With continuous frost, both material drifts fell in 28 pairs and rose in 26.](penalties/paired.svg)

**Where did the drift increase start?** The [material inputs](penalties/Path.md) already carried it. Although thickness drift fell, rime drift rose by 0.30%. With all pairs included, drift in the frost signal rose by 0.82% before rounding and 21.58% after rounding. Omitting pair 30 reversed the continuous change at the input to the network. Both shading measures followed the direction of the frost input in all four comparisons. This limits what we can attribute to the neural material.

**Why did continuous frost drift rise?** A [decomposition of the same predictions](drift-terms/Results.md) separates changes in the physical contrast from shifts shared by the two histories. Before coverage, the two squared contributions together fell by 9.25 × 10⁻⁹. They also cancelled each other less. The cross term rose by 17.82 × 10⁻⁹, leaving a net increase of 8.58 × 10⁻⁹ in mean squared drift. With reference coverage, the squares alone already increased. Both overall increases reversed when pair 30 was omitted from scoring.

**Could a different path change that explanation?** The two contributions [can switch signs in a constructed example](path-bounds/Plan.md#synthetic-witness). On these 164 pairs, however, the [bounds for every path](path-bounds/Results.md) along which neither thickness nor rime reverses direction give the same conclusion before coverage. The sum of squares fell by at least 7.57 × 10⁻⁹ and the cross term rose by at least 16.15 × 10⁻⁹. The two contributions therefore cancelled each other less under every such rule. The bounds apply to these fitted predictions. They leave the sensitivity to omitting one storm unchanged.

**Which storms accounted for the increase in frost input drift?** With continuous frost, one pair contributed more than the net increase. With eight-bit frost, that pair contributed nothing to the increase. Before applying the coverage mask, we [reconstructed its contribution](penalties/Cancellation.md) by subtracting the sum over the remaining 163 pairs from the full sum. The table shows changes from the lower to the higher interaction weight in summed squared drift. We multiply frost by 255 before squaring so both columns use squared code units.

| Storm pairs | Continuous frost | Eight-bit frost |
|---|---:|---:|
| Pair 30 | +0.276872 | 0 |
| Remaining 163 | −0.185395 | +11 |
| All 164 | +0.091477 | +11 |

The magnitude of pair 30’s drift rose from 0.646 to 0.833 codes before rounding. After rounding, its magnitude was one code at both weights. The entire rise from 23 to 34 squared codes came from the other 163 pairs collectively. These totals neither identify the sign of the pair's drift nor measure its contribution to the final shading. [Small scoring checks](penalties/test_scores.py) illustrate why the order of rounding, differencing and pooling matters.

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

On the 508 nights with a resolved sign, [overall accuracy](chronology/Accuracy.md) fell from 486/508 to 479/508. With equal weight per sign, the reading raised balanced accuracy from 50.00% to 79.66%. The ten-second comparison also lost seven correct signs overall. All 512 nights contributed to the error estimates, including the four whose reference signs were unresolved.

We next [changed only the reliability of the saved order flag](flag-reliability/Results.md). At a 10% probability of error per history, independent mistakes gave a smaller interaction error than using five adaptive frost bits alone (0.29872 versus 0.52417) but worse balanced sign accuracy (74.32% versus 76.08%). At 28.125% error the order-aware forecast still had lower interaction error under independent mistakes, yet lost when the two flags were always wrong together. Pairing could not change mean endpoint or action errors at a fixed rate. These are assumed failure probabilities in the two-second replay.

A single flag must apply across the windshield. On [85 of the 512 nights](flag-reliability/Surface.md), two sites favoured opposite error pairings for their normal vectors. Enforcing one pairing per night reduced the range of expected normal errors by only 0.00374% relative to letting each site choose independently. For roughness there was no reduction. The two-second replay thus separates a detectable violation of shared history from its small effect on the aggregate score.

Under [synthetic lighting](sensitivity/Lighting.md), the same reading reduced shaded interaction error by 31.3–34.4% across three materials, two light groups and two replay steps. A [fitted table with a quadratic term](lookup/README.md) used 894 coefficients and beat the network on endpoint error throughout. Small neural advantages on the interaction under four off-plane lights disappeared when one light was removed in a post hoc check. The table exploited knowledge of the analytic target. No independent photograph entered this comparison.

The [assignment rules](availability/Transfer.md) separate two kinds of exclusion. Each forecast fold excludes 128 whole nights, 32 for each of four surface phases. The scalar model does not receive the phase. Both material fits exclude all four phases during calibration, but the same phases recur across forecast folds. Each phase also selects its own set of sampling locations. Omitting a phase therefore changes the nights and locations together with the surface pattern.

A [site identification test](sensitivity/Sites.md) exchanged entire reference traces between mutually nearest probes. Each exchange applied to both forecasts and all 128 nights using that surface pattern. Across all 12 comparisons, the extra frost reading still lowered shaded interaction error under every allowed exchange pattern. Each of the 8 material rankings with forecast states could reverse under at least one allowed pattern. In 3 of those comparisons, one pair exchange could erase a strict preference. The original labels are known. The test measures sensitivity to losing them, without estimating how often such errors occur.

With [balanced lighting histories](display/Order.md), the arrival reading still reduced interaction error in all 12 comparisons across the full range of common two-frame blend weights. With replay states, the table retained its advantage over the neural material in all four comparisons. With forecast states, changing the previous light and blend weight could reverse six of eight material rankings. Bounds were inconclusive for the other two. These are numerical results for a linear blend on the same synthetic nights. They do not quantify visible differences.

[Who chooses the light?](display/Scope.md) The forecast using the arrival reading won all 12 comparisons under any single mixture shared across all nights and sites within each light group. Allowing one direction per night, selected using that night's errors and applied to all 64 sites, could reverse all 12 rankings without blending. For the two materials evaluated with forecast states, even one fixed direction for the whole study could reverse the ranking in each of eight comparisons. These are worst cases selected separately for each comparison. They do not estimate how frequently a camera or renderer encounters them.

With [uniform random light choices](sampling/README.md) independent of the errors, the forecast using the arrival reading won all 12 comparisons under every global and four-fold assignment. With one independent draw per night in each light group, the probability of losing any of these strict wins was bounded above by 10⁻⁹⁹. Material rankings were more fragile. At least one table versus network ranking reversed in 14 of 32 global assignments (43.75%) and 759,852 of 1,048,576 fold assignments (72.47%). A [sixth-moment calculation](moments/README.md) puts the probability of at least one strict material reversal under nightly draws at **15.18% or more**. Its exact value remains unknown. These probabilities describe light selection on fixed synthetic responses.

### 3.4 Recovering a contact effect and ranking materials require different precision

A forecast can be useful even when the experiment cannot reliably distinguish two implementations. We tested this distinction on a [synthetic film](contact/README.md). We added a mark at three seconds in one branch, left it out of the other and applied the same partial wash at seven seconds. Both materials received the prescribed film state. A control predicted zero change between branches. This isolates the material comparison from prediction of physical recovery.

For each of 165 interior sites, we subtracted the unstamped reading from the stamped one. Here we used mean squared error in that signed change, separately for roughness and the normal vector. The [reference fields](shift/Plan.md) were sampled by bilinear interpolation on a 10 mm grid. Both methods faced the same translated reference. For fixed predictions p and q and reference change d, their difference in squared errors is

    ‖p − d‖² − ‖q − d‖² = ‖p‖² − ‖q‖² − 2(p − q) · d.

The right side is affine in d. Within each interpolation cell it is therefore affine in each translation coordinate with the others fixed. The extrema over a rectangular region occur at cell corners, including the points where a grid line cuts the region. This gives [attainable bounds](shift/Results.md) without sampling a few convenient shifts.

At eight seconds, both the network and the fitted table beat omission on both channels for every shared translation up to 2.5 mm per axis. On each channel considered separately, that same uncertainty allowed either method to win. At exact registration the table won both comparisons. A tie first became possible at about 0.288 mm for roughness and 0.034 mm for normals. Allowing each branch its own translation up to 2.5 mm could even let omission win either normal comparison. We bounded each comparison separately, so the shifts that reverse those rankings may differ. The roughness comparisons with omission remained strict.

![At eight seconds, the two contact-aware methods retain an advantage over omission across larger shared shifts than the table retains over the network.](shift/limits.svg)

At twelve seconds the unstamped field was constant, so separate translations and a shared translation gave identical bounds. Before stamping, after removal and after record eviction, all three methods tied. These distances quantify sensitivity to registration in a constructed field. They do not measure camera accuracy or human perception.

**Could the same shift favour one material throughout?** We [kept one reference offset](shared-shift/Results.md) across both channels and both active times. At perfect alignment the table won all four comparisons. Across the square of allowed translations, the table kept that four-way lead on 0.004% to 0.006% of the area. The network won all four on 27.693% to 27.716%. Only nine of the 16 strict ranking patterns were possible. The two materials still beat omission throughout the square. Area measures sensitivity to displacement. Estimating how often a ranking changes in practice would require the distribution of registration errors.

![Shared reference shifts that favour one material at eight seconds need not do so at twelve seconds.](shared-shift/alignment.svg)

**Can separate error histograms tell us how often the network wins?** We [kept each shift coordinate uniform](registration-law/Results.md) over the same range. Independent coordinates gave the network all four wins with probability 27.69–27.72%. With the same marginal distributions, one pairing of coordinates gave zero such wins and another gave 123/256 (48.05%). Even with independent fair signs, two ways of pairing the magnitudes gave 20.70% and 34.38%. Both had zero correlation. These constructions show why a calibration record should retain horizontal and vertical residuals together. They do not estimate the distribution of any camera's errors.

**Can a material win on average without ever winning all four comparisons together?** Under the pairing with zero probability of a simultaneous neural win, [the network had smaller expected squared error](registration-law/Means.md) on each channel at both times. With each shift coordinate still uniform over ±2.5 mm, even arbitrary dependence could change each mean difference by less than 24% of its independent magnitude. No mean could reverse or tie. The result depends on the marginal distributions. At perfect alignment the table won throughout. We have no evidence these small synthetic differences are visible.

![Expected reductions in material error stay positive under all pairings with the specified uniform marginals.](registration-law/means.svg)

## 4. Interpretation and limits

The reference matters when measuring drift. In a [separate check](penalties/Conditional.md), we gave each material and the analytic target the same four frost codes. Across 6,906,894 ordered quadruples with unchanged input contrast, the base produced zero drift but missed the target’s changing response. Its RMS errors in roughness and normal drift were 0.009881 and 0.003876. The neural material changed more and had smaller errors of 0.000372 and 0.000539. Here the target follows the supplied inputs. In the storm comparison the reference for each history is fixed, so faithfully rendering a spurious state change still counts against the full system.

A [fitted 24-knot table](penalties/Choice.md) changed the conclusion by channel. Its roughness drift error was smaller than the network’s (0.000070 versus 0.000372 RMS), while its normal drift error was larger (0.000595 versus 0.000539 RMS). Both rankings held for shifts of one code. This test uses one surface phase and an analytic target whose structure informed the table design.

An [earlier windshield test](lookup/README.md) asked a different question. With reference states in two groups of 128 nights each, the table had smaller errors on all four measures. These were endpoint roughness and normal angle after idling, plus the signed roughness responses to weather order and to idling with defrost. On longer nights with predicted state, the intervals for the two response differences included zero. The code comparison above measures a difference of normal vectors across histories and schedules. A smaller angular error at one endpoint need not predict a smaller error in that difference. The two tests also used different inputs, so we cannot isolate the effect of the metric.

The most consequential distinction is between preserving the level of a quantity and preserving its response to a changed history. A smaller endpoint error can be useful even when most of it cancels in the contrast. A more stable contrast can coexist with a less accurate estimate of that contrast. Passing the state through a nonlinear material and a discrete interface adds another source of sensitivity.

The pond, exposure, windshield and contact studies answer different questions. Their separate synthetic samples cannot establish end-to-end performance. A [separate recurrent correction](transition/README.md) improved rime but increased weather-order error on 128 development pairs. We retain the physical solver and the fitted material as controls. No result here establishes a learned advantage in a game, transfer to natural ice or a perceptible difference in motion.

A measurement can introduce a third source of variation. [Kim, Wilburn and Ben-Ezra, Eq. 4](https://www.microsoft.com/en-us/research/wp-content/uploads/2010/09/Kim-ECCV-final.pdf#page=3) model changing orientation at fixed reflectance. [Gu et al., §4](https://www.cs.columbia.edu/CAVE/publications/pdfs/Gu_TOG06.pdf#page=3) discuss the need to capture changing materials quickly. In our [synthetic check](contact/Sweep.md), a flat surface brightened while four lights fired in sequence. In 8 of 24 orders, a tilted surface with constant diffuse gain could explain the same readings. In one such order, the [three-light predictor](contact/Withheld.md) reproduced 4 of 4 excluded readings exactly and got 0 of 4 simultaneous targets right. A good prediction under a new light can therefore preserve a timing error. To interpret a signed difference between histories, establish a common measurement time independently of the solver schedule.

Observation spacing alone can hide a discrepancy. In a [field survey of repeated wheel passes](traffic/README.md), the LKT plot's measured surface volume never increased at ten-pass checkpoints. Between passes 25 and 30 it rose by 8 L. A nonincreasing curve needs at least 3.5 L of extra tolerance per observation after allowing for printed precision. This concerns measurement schedules. It cannot identify a physical cause or test a solver.

[Allowing a constant offset after uphill passes](pass-direction/Results.md) reduced the LKT discrepancy to 3 L on the positive-pass schedule. All optimal offsets were between −8 and −1 L. Requiring that the average loss per pass also never increase changed the optimal offset to +7.675 L. Under this stronger assumption one offset required 4.317 L more tolerance than separate curves for the two directions. The gap was zero on the other two plots. The inferred sign therefore depends on the assumed damage law.

**What do measured surfaces tell us?** In [laboratory measurements of snow](snow-angle/Results.md) at 700 nm, all nine complete angular sweeps passed the [within-view tests](joint-shape/Results.md) at 1% error per reading. But a [pair of viewing angles](cross-view/Results.md) exposed a limitation. At the nominal directions, no mixture of the specified flat GGX lobes and constant diffuse reflection could match both readings within 5% for any of the three specimens.

In a [repeated rainfall experiment](rainfall-memory/Results.md), the last five events each delivered 20 mm. For each of nine soil groups, we allowed three fixed predictions of surface height standard deviation, one for each possible tray, with free reassignment at every observation. The smallest achievable worst discrepancy ranged from 0.095 to 1.045 mm. Three predictions fit the surface area ratio exactly in three groups. These are bounds on recorded relief. Measurement uncertainty, elapsed time and accumulated dose prevent a causal interpretation of order.

In a [retrospective transfer test](rainfall-memory/Transfer.md), we kept one early survey and added the average change observed in two other textures under the same preparation and rain schedule. Across 27 targets two to four events later, mean absolute error in height standard deviation was 0.576 mm, against 0.772 mm using the other textures' mean directly and 1.283 mm keeping the survey unchanged. Only one of three held textures improved against both controls. Refreshing the survey one event before each target reduced mean error to 0.188 mm but worsened eight predictions. One early transfer predicted an impossible surface area ratio below one. The donor trajectories include the target event. This tests transfer under a known schedule.

This conclusion depends on the detector. Inside a 2.05° half-angle, [unrestricted angular weights](receiver/Results.md) allow all three pairs to fit at 5%. If the [mean ray points along each nominal axis](centroid/Results.md), all three again exclude the model. Even the closest specimen requires more than 5.44% adjustment to at least one reading. Allowing a mean displacement of one tenth of the tangent radius leaves that specimen unresolved. The true detector response is unknown. This retrospective check constrains one reflection law. It does not compare learned and conventional shading on real snow.

A [soil study](soil-colour/Results.md) illustrates how hard it can be to test whether an extra state variable helps. We grouped 679 mean spectra of one sample by the moisture reported at 2 cm depth. We allowed each group its own spectral shape and each observation an arbitrary brightness. At 470, 550 and 650 nm, 2 of 127 groups with repeated readings required more than 5% relative error in at least one band. Adding temperature reduced the required tolerance below 0.4% but left just five pairs. In a [retrospective comparison](repeat-support/Results.md) preserving the number of pairs at each moisture reading, all three possible partitions tied. The pair setting the worst error was unavoidable. This score cannot show whether temperature helps predict the spectrum.

A decisive test needs independent material measurements, verified correspondence during camera motion and observations of real contact. The [prospective protocol](PROTOCOL.md) compares ordinary, fitted and learned shading at the same physical state before varying the state predictor. If ordinary shading matches the learned material on held-out lights, motion and blind comparisons, the neural component has no demonstrated benefit. The [supplement](SUPPLEMENT.md) records failures, coverage and contact checks, source limitations and the remaining measurements.

## Reproducibility

Run `python -B reproduce.py` in the [documented environment](README.md). The [public data notes](DATA.md) identify the synthetic inputs, reference calculations and reused groups. The complete release includes the negative comparisons and the [numerical reports](penalties/weather.txt). All studies are exploratory.
