# Supplementary evidence for the ice prediction and shading study

[Main article](PAPER.md) · Rain & Salt Research · 19 December 2026

The extended record preserves the earlier working paper’s section numbers. Sections 1–3 develop the question and model. Section 4 covers the exploratory studies, including failed comparisons and the [decision table](#411-which-decisions-does-the-evidence-support). Section 5 distinguishes the measurements still needed from checks that can be made with synthetic controls and published metadata.

## 1. Research question

Suppose two ponds experience the same weather blocks in opposite orders, followed by the same thaw. At a fixed site, how much thicker is the ice on the pond that received the wet block first? A model that adds the same thickness error to both ponds will answer that question exactly. A model that predicts the average thickness for both will erase any difference. Neither score alone tells us whether the model has preserved the history.

We ask two questions. First, when earlier observations reveal something about the site, do they improve both the final state estimate and the signed effect of changing the history? Second, does a more stable estimate of that effect also stabilize roughness and shading normals when we vary the update schedule? The first comparison uses wind to expose local shelter and calm air as a control (§4.10). The second uses a separate set of histories, keeps the weather fixed within each history and moves an intermediate solver step (§4.2.3). A rise in either material drift defeats the joint stability claim for that correction.

## 2. Related work and scope

[Littman, Sutton and Singh](https://proceedings.neurips.cc/paper/2001/file/1e4d36177d71bbb3558e43af9577d70e-Paper.pdf) characterize state through predictions of observations under future actions. Our two defrost outcomes test a single response at one horizon. They cannot certify that a state supports arbitrary future actions. [Shlezinger and Eldar](https://arxiv.org/abs/1908.06845) design quantization for downstream estimation or classification. Our adaptive bins optimize separation of paired inputs without using response labels. The comparison in §4.6.4 leaves open how a code trained directly on response error would perform.

**Consistency across subdivisions of an action sequence has direct precedent.** [Deep-OSG](https://arxiv.org/abs/2302.03358) learns variable-time operators for autonomous dynamics. [4DGS-JEPA, equation 24](https://arxiv.org/html/2609.25036v1) explicitly compares one advance with successive advances under the same ordered actions. Its first version leaves evaluation in action-conditioned environments and appearance-sensitive prediction for future work. [Counterfactual Quotient Models](https://arxiv.org/html/2608.22092v1) use synchronized branches to isolate action effects. [OneWorld](https://arxiv.org/html/2609.30946v1) tests whether several outcomes are consistent with one physical mechanism.

[Interactive snow simulation](https://onlinelibrary.wiley.com/doi/10.1111/cgf.13379) already combines weather, melting and ski tracks. [Liu and Ritschel](https://arxiv.org/html/2410.07128v1) learn changing, relightable appearance from an exemplar, including roughness and a height-derived normal map. Their [capture notes](https://github.com/ryushinn/ode-appearance/blob/main/data/README.md) describe melting ice and drying clay. We use no images from those datasets.

[Dorsey and colleagues](https://graphics.cs.yale.edu/sites/default/files/dorsey_flow.pdf) stored absorbed water and deposits in surface maps. [Günther and colleagues](https://www2.in.tu-clausthal.de/~cgstore/publications/old/MaterialAging.pdf) used evolving material amounts to derive maps including tangent-space normals. Both precedents matter for [interpreting surface memory](scope/Flow.md). A physical model can preserve a stain after water evaporates. A learned model that beats a wetness-only baseline could simply have access to a missing variable.

Our contribution is a set of reproducible synthetic checks for measuring when a model loses a physical effect, when a mask conceals the loss and when a changing set of sites alters the conclusion. The [broader comparison and derivation](scope/README.md) motivate a narrower experiment. At fixed surface locations, does training for agreement across update schedules improve the signed response to a changed history while preserving absolute state and material accuracy? Whether a learned method adds value over a physical update and a fitted material remains open.

## 3. Proposed method

For a surface element with a stable identifier and local coordinates u, store compact state z. Let H contain the ordered local forcing and actions over an interval, including durations. Let G denote the fixed scene geometry and material support, and c the camera and illumination. A candidate implementation learns

    z_end = F(z_start, H)
    material(u) = bound(base(u) + support(u) × D(z_end, u, base(u)))
    image = engine_render(G, material, c)

The first experiment restricts D to shading-normal and roughness corrections. Give each surface a fixed detail seed. Keep the macro footprint, visibility support, depth, collision mesh and gameplay state under engine control. Use physically bounded material values and normalized shading normals. Freeze the material state between same-time camera views. Specular highlights may move with the eye. The underlying surface detail must remain registered.

For consecutive subsequences A and B, compare F(z, A followed by B) with F(F(z, A), B). Both calls receive all the same events, including any intervention between images. Compare decoded physical quantities and appearance under a common camera. Also supervise the signed difference between runs of A then B and B then A against paired reference differences. A constant state can satisfy the first constraint. A model that invents a difference on every pair can appear sensitive to order. Absolute targets, same-history controls and pairs whose reference effects vanish are therefore necessary.

For a [matched four-cell comparison](scope/README.md), cross two histories with two schedules. With equal weights and a common reference per history, the squared history and schedule penalties both emphasize the error in how the history response changes across schedules. Giving each penalty unit weight alongside mean squared endpoint error weights this interaction nine times as heavily as common bias. This algebra specifies the cost of a given residual. Predictive performance must be measured separately.

We [specified a comparison](penalties/Plan.md) that raises the interaction weight from one to nine while leaving the other three weights unchanged. A separate control scales the whole data term to match the sum of weights relative to the fixed ridge penalty. We verified the [two implementations](penalties/README.md) on deterministic matrices. The correction acts once after two physical steps. This isolates the loss in a convex fit and limits the question to preserving a history difference already present at the start of the common block.

## 4. Existing evidence

In the [exploratory frost experiment](DATA.md), the ordered and unordered regressors had held-out mean absolute errors of 0.0857 and 0.3617 in a unitless frost intensity after idling. A coarse physical solver achieved 0.0903. The [paired interval](metrics.txt) for the solver’s error minus the ordered regressor’s error spanned −0.0195 to +0.0279. In the longer-event set the coarse solver had lower mean error. All large ordinary-test contrasts favored rain first, leaving a shortcut.

The regressor was given an event-order bit and predicted three fixed outputs. The release starts from simulated intensity labels. This demonstrates information loss under an unordered input. It leaves open the value of a learned state update, neural enhancement, generalization to new surfaces and interactive cost.

### 4.1 Separating state error from appearance error

We trained a [streaming readout](dynamics/README.md) on the earlier frost histories and a [915-parameter material network](materials/README.md) on a separate analytic surface family. The readout uses fixed exponential histories including heater state. The material takes a scalar, a fixed surface phase and local coordinates, predicting a constrained normal and roughness. Four phase seeds were withheld from material fitting. With the same reference intensity as input, the network reduced ordinary-group roughness error from 0.01266 for a quadratic fit to 0.00073. The exact target itself has zero error. The target and the network both use tanh nonlinearities.

In the [crossed test](coupled/README.md), using the predicted intensity raised the network's roughness error to 0.03477. The coarse solver with the same network gave 0.04825. On longer events these values were 0.03086 and 0.03070. Paired intervals for all four longer-event differences included zero. A subsequent [release diagnostic](coupled/melt.txt) counted predicted intensity above 0.2 in 11 of 181 branches with zero intensity in two physical replays. Coarse physics had no such large errors. The material releases detail exactly at zero input. State prediction decides when zero is reached if coverage is unconstrained.

### 4.2 Learning the update

We trained a [recurrent correction](transition/README.md) to the coarse heat and rime update of an isolated pond cell on 512 generated pairs and evaluated 128 development pairs. A shared warm segment cleared all ice. Before that segment the change in absolute error relative to the coarse step was −0.00956 for rime, +0.01464 mm equivalent for heat and +0.00653 mm for the signed order effect on ice thickness. All three paired intervals excluded zero. Splitting each block eight ways changed the learned heat by up to 1.96 mm equivalent. The continuous solution stayed within 10⁻¹⁴ in double precision. This cell exposes all its physical drivers. It supplies no evidence that learning improves the known law. The reserved test groups remain ungenerated.

#### 4.2.1 Does a shorter update change the effect of weather order?

We [replayed the 512 training pairs](subdivision/README.md) with one or eight calls per constant weather block. Every schedule used the same ten-second reference. The learned correction's mean absolute error in the signed thickness response increased from 0.017571 to 0.113623 mm. Coarse solver error fell from 0.012513 to 0.003167 mm. The RMS change in the predicted response across schedules was 0.172675 mm for the correction and 0.028470 mm for the coarse solver. Some subdivided intervals were shorter than those used for fitting.

With one call the learned correction had lower roughness and normal response errors than the coarse solver through the same frozen neural material. With eight calls the ranking reversed on both measures. The continuous solution had lower errors than both at either schedule. Among the learned predictions 83 of 677 changes in the packed frost value fell under a closed reference gate. After washout all methods agreed on zero thickness. This training diagnostic establishes sensitivity to subdivision in one model. It does not show that a consistency penalty improves transfer.

#### 4.2.2 Does the timing of a preview matter?

For [164 training pairs](observations/README.md) we requested a preview early or late in the same constant weather block, then evaluated the endpoint. Both schedules used two calls. Saving the preview swapped the order of the same two step lengths. The RMS change in the signed thickness response was 0.003428 mm with the learned correction and 0.000410 mm with the coarse update. Only the learned update changed any packed frost values across schedules (33 of 328 branches). With reference coverage held fixed, its RMS changes in roughness and normal responses were 0.000546 and 0.000083. Whether these changes are perceptible remains unknown.

Discarding the preview removed timing sensitivity by construction. Compared with that baseline, saving the preview improved coarse response accuracy and worsened learned accuracy at both times. Separately, on 56 pairs where both full and eighth durations fell on the training grid, using eight calls increased learned response MAE from 0.005223 to 0.036862 mm. The number of corrections and the intermediate states can still differ. The learned update returned its input at zero duration by design. At one millisecond, outside the training range, its mean absolute heat difference from the coarse solver was 0.021598 mm ice equivalent. These are tests of a synthetic update rule.

#### 4.2.3 Does extra interaction weight preserve the history response?

The 164 eligible pairs came from 512 synthetic pond training pairs. Both histories entered the common block at their own reference states. The material received the reference coverage map for each branch, held fixed across schedules and methods. These results measure preservation of an existing response under a different update schedule. Predicting coverage from weather would require a separate test.

We [cross-fitted six terminal corrections](penalties/README.md) on the same 164 training pairs, excluding both histories and schedules together in each fold. Raising only the interaction weight from one to nine reduced the RMS change in the signed thickness response from 0.001279 to 0.001178 mm. Yet the corresponding drift in roughness increased from 0.000660 to 0.000770 and in the normal vector from 0.000102 to 0.000120. The packed frost value changed between schedules on 67 of 328 branches with the higher weight and 57 with the lower weight.

Thickness response MAE rose by 0.00000128 mm relative to the lower weight and fell by 0.00000035 mm relative to the uniformly scaled control. Both directions persisted with the two-second reference. Against both controls, roughness response error fell while normal response error and both material endpoint errors rose. The higher weight failed the planned joint criterion. Even the uncorrected coarse solver had lower thickness response error than all six fits. These small synthetic differences give no measure of perceptual impact.

A [retrospective input audit](penalties/README.md#did-the-compared-runs-receive-matching-inputs) verified that moving the intermediate update preserved the realized weather and each branch's starting state. All nine methods passed their own frost signal and the correct shared reference coverage to the same 16 material sites. These checks rule out mismatches at the inspected interfaces. They do not test the physical equations or the choice to round frost to a byte.

A [follow-up](penalties/Precision.md) removed rounding of predicted frost while leaving the reference coverage, neural material and physical predictions unchanged. The higher weight still increased roughness and normal drift, by 3.12% and 3.34% respectively. With eight-bit frost the absolute increases were 10.54 and 9.97 times as large. The direction survived this change in precision.

A [retrospective breakdown](penalties/Concentration.md) found that 67 of 164 pairs had less thickness drift with the higher interaction weight. Within this subset, 47 pairs tied on both byte-based shading measures. With continuous frost, the five largest absolute contributions accounted for 63.0% of the total absolute change in squared roughness drift and 65.6% for normals. Omitting the same pair reversed both continuous increases. Removing its entire fold reversed the normal increase alone. These are score sensitivities on fixed predictions, with overlapping training data across folds.

A [second audit](deletion/Results.md) removed each storm pair from training too. It held the other 163 scored pairs and their fold assignments fixed. Thickness drift still fell in all 164 comparisons. With eight-bit frost, both material drifts still rose in 126 comparisons. With continuous frost, both rose in 162. The two exceptions were pairs 30 and 106. The audit measures the combined effects of recalculating feature scales and fitting coefficients again.

[Tracing the material calculation](penalties/Path.md) showed that the base roughness term alone had the same direction of change as full roughness in both representations and both scoring sets. Across all pairs, the base term accounted for 83.97% of the rise in mean squared roughness drift with continuous frost and 87.73% with eight-bit frost. These are algebraic shares of a difference in mean squares. They exclude the cross term. Normalization preserved the direction of the change in vector drift throughout.

![Relative drift changes at each stage. The continuous frost signal and both final material drifts fall after omitting pair 30. All three still rise with eight-bit frost.](penalties/stages.svg)

The [integer reconstruction](penalties/Cancellation.md) isolates an important difference between the representations. In code units, pair 30 contributes about 0.277 to a net increase of 0.0915 in the sum of squared continuous input drifts. After rounding, its squared drift is one under both weights. The entire increase from 23 to 34 squared codes comes from the other pairs collectively. These totals precede coverage and cannot identify the contribution of that pair to final shading.

An [exact shared-threshold check](penalties/Shared.md) shows why independent rounding errors are an unreliable model of the contrast. A common offset preserved its mean before shading. The variance could be larger or smaller than with independent offsets. The ordering of two invented records reversed over one quarter of the offset range. We have no corresponding frequency estimate for the storm comparison.

### 4.3 Registration on a plane

The [registration test](materials/README.md) observes an unchanged analytic plane from two perspectives. Evaluating the same recovered coordinates directly gave maximum channel drift below 5 × 10⁻¹⁵. Sampling the second 256 × 256 view bilinearly produced mean absolute discrepancies between 0.000267 and 0.000277. Changing the detail seed in that view increased discrepancies to 0.01965–0.04144. This negative control can detect a strong registration error. It does not test a changing mesh, reflections, occlusion or a temporal reconstruction algorithm.

### 4.4 What can be recovered when wind shelter is unknown?

We varied bank exposure over 17 equiprobable values for each of 96 training weather templates. A [preliminary inverse fit](shelter/README.md) matched the most recent or all three hourly coverage, thickness and frost triplets. All other drivers and the initial state were known. With wind, three observations identified one compatible exposure in 65.4% of cases versus 33.2% with one observation. Mean absolute future thickness error fell from .01907 to .00860 mm. Using the same neural material and true coverage mask, synthetic roughness error fell from .000695 to .000510.

Under a still-air prefix all candidates were indistinguishable. In 53.1% of those histories the spread in future thickness exceeded .2 mm in at least one order. On this discrete grid, the simple fit reached the conditional median error bound for thickness to reported precision. This shows where history carries information. It leaves the case for learning open, especially given the small absolute differences and the stronger observations available here than in an ordinary RGB image.

An [off-grid sensitivity experiment](exposure/README.md) reuses these 96 training storms at 16 intermediate exposures. Its primary comparison holds the number of candidates fixed at 4,096 and varies access to earlier readings. Removing wind, weakening it, dropping the first sample and perturbing the observed bytes probe different reasons for failure. [Individual comparisons](exposure/REPORT.md) share synthetic weather and initial states. The input and output use the same physical solver, so the experiment cannot measure robustness to an incorrect equation or to uncertain future weather.

In the [unperturbed case](exposure/case-00.md), three readings decreased thickness MAE from 0.01944 to 0.00980 mm. The paired difference was −0.00964 mm (95% storm interval −0.01301 to −0.00657). Gated neural roughness MAE fell from 0.000708 to 0.000535. Under [calm wind](exposure/case-01.md), the corresponding thickness advantage was exactly zero. The calm tie held at [one](exposure/case-05.md) and [three](exposure/case-09.md) levels of measurement perturbation. All nine windy conditions favored history. They reuse the same storms and cannot count as nine independent replications. These effects concern measurements supplied by the simulator. The calibration assumption and small absolute error preclude any claim that the change would be perceptible in a rendered image.

#### 4.4.1 What did the noise model contribute?

A [separate diagnostic](likelihood/README.md) used 96 fresh synthetic training storms. With wind, 4,096 candidates and ±1 integer perturbations, fitting the clipped noise likelihood reduced thickness MAE from 0.014720 to 0.012516 mm compared with least squares. The paired difference was −0.002204 mm (95% storm interval −0.003924 to −0.000964). Selecting the lower median among all candidates consistent with the noise bound gave 0.012481 mm. Weighting the clipped boundaries changed just 46 of 1,536 selections relative to that simpler rule. We found no added accuracy from boundary weighting in this primary condition. All three rules agreed without noise or under a calm prefix. These estimates depend on a known error law and idealized byte observations.

### 4.5 Does the network retain its advantage at comparable parameter count?

We fitted a [24-knot table plus a quadratic](lookup/README.md) with 894 coefficients to the same synthetic material examples as the 915-parameter network. Under two-second state on ordinary nights, mean roughness error was .000051 for the table and .000734 for the network. Normal error was .03143° and .04847° respectively. Both event-order and heater-effect errors also favored the table under reference state in each split. This design exploits prior knowledge that the target has one dominant nonlinear ridge. The network’s success against the smaller quadratic gives no basis for a general claim of neural superiority.

On longer nights with predicted state, differences between the two models in order and heater effects were unresolved. For all four metrics, the error change induced by switching from reference to streaming state in the network exceeded the difference between the two approximations at the same state. The comparison reuses inspected synthetic cases. Independent appearance, runtime and temporal evidence remain necessary.

### 4.6 How much of the surface error comes from weather prediction?

Each row holds the weather state source fixed and changes only the material approximation. Each column holds the approximation fixed and changes the source of its input. The target is the analytic material driven by the two-second replay. Both outcomes are mean absolute errors after idling, with 128 paired nights per group. Smaller values indicate closer agreement with the synthetic target.

| Events | Input state | Roughness, table | Roughness, network | Normal angle, table | Normal angle, network |
|---|---|---:|---:|---:|---:|
| Ordinary | 2 s replay | 0.000051 | 0.000734 | 0.03143° | 0.04847° |
| Ordinary | 60 s replay | 0.048050 | 0.048253 | 0.33954° | 0.35006° |
| Ordinary | Streaming estimate | 0.034530 | 0.034773 | 0.24335° | 0.25613° |
| Longer | 2 s replay | 0.000059 | 0.000844 | 0.03547° | 0.05644° |
| Longer | 60 s replay | 0.030271 | 0.030705 | 0.22735° | 0.24437° |
| Longer | Streaming estimate | 0.030500 | 0.030858 | 0.22086° | 0.23650° |

On ordinary nights, using the streaming estimate instead of the two-second replay increased the network’s roughness error by 0.034038. At that same streaming estimate, switching from the network to the table reduced the error by 0.000243. The larger change came from the state input. This comparison depends on the chosen analytic target and has no calibrated threshold for what a player would notice. The [paired results](lookup/results.txt) include uncertainty intervals and both intervention measures.

#### 4.6.1 Does weather order change the effect of defrost?

An additive model can represent separate weather and action effects while predicting zero interaction. In a [training diagnostic](interaction/README.md) we subtracted parked frost intensity from intensity after 180 seconds of idling with automatic defrost. We then subtracted this response under cold followed by rain from the response under rain followed by cold. Across 512 nights the mean absolute interaction was 0.65503 in the two-second replay. Relative to the discrepancy between ten-second and two-second interactions, 486 signs were positive, 22 negative and four unresolved. All nights remained in the error estimates. A 60-second replay incurred mean absolute interaction error of 0.19299. Changing the step affects the whole night, including the state at arrival.

We repeated the contrast at 64 fixed points per night using a common tangent frame. With two-second states, neural minus table error was 0.000844 for roughness (paired 95% interval 0.000805 to 0.000881) and 0.000349 for normal vector distance (0.000328 to 0.000369). The table won both comparisons. Feeding the network 60-second states instead increased the respective errors by 0.086989 and 0.009647. These results are conditional on four synthetic planes with full support. The exports cannot separate idling from automatic defrost, establish agreement after resuming from saved state or measure clearing after release.

#### 4.6.2 What would be lost by saving only a frost reading?

One reason to retain history is that two histories can give the same recorded value at arrival and respond differently to the next action. We [derived an error bound for a restricted predictor](memory/README.md) on the same 512 training pairs. It receives an arrival frost code, the action and inputs shared by both orders, including the future forcing. It sees no event order or other saved state. We divided the unit interval into 256 equal bins and included 1 in the final bin.

If the two orders give the same code, the predictor must give them a common action response C. For true responses A and B, its mean error across the two orders is at least ‖A − B‖/2 by the triangle inequality. We used absolute differences for scalar responses and Euclidean distance for changes of the shading normal. Pairs with different codes contribute zero to this bound.

In the two-second simulation 121 pairs had the same code, including 116 in the highest bin. The same pairs collided at ten seconds. For all 121 the scalar response gap exceeded its change between simulations. Over all 512 pairs the two-second lower bounds were 0.032056 for dimensionless frost, 0.015660 for roughness and 0.001685 for normal change. At 12 bits the frost bound fell to 0.000953. Exact exported readings separated all pairs. These bounds concern one encoding and previously inspected histories. They establish neither a sufficient state for future storms nor an advantage for learning.

#### 4.6.3 Would a different encoding remove those collisions?

We then [solved for the smallest monotone threshold encoding](memory/Separation.md) that separates both orders within each inspected pair. A threshold t separates two readings l < h if l < t ≤ h. A single set of 28 thresholds separated all 512 pairs at both integration steps. We found 28 mutually disjoint intervals among these requirements, proving that fewer thresholds cannot suffice. This gives 29 output levels, which take five bits per reading plus a shared threshold table.

A [second test](memory/StablePlan.md) requires the code for each history to stay fixed when the solver step changes from two to ten seconds. A single nondecreasing table has to assign the same code to all readings between the two outputs for that history. Even if the two histories of a night have disjoint ranges, [another night can connect those ranges](memory/StableExample.md). With the earlier cuts, [26 histories changed codes](memory/StableResults.md). Under stability, 27 cuts separated all but two nights. One direct overlap and one chain forced collisions at any precision. At both resolutions the chain contributed more to the lower bounds on action error in frost, roughness and normal response.

The 26 changes belong to one particular table. The [minimum number of histories changing codes](memory/ChangesResults.md) while separating both orders on every night was four with 28 thresholds, three with 29 and two with 30. In the selected 30-threshold solution one history moved by one level and the other by two.

The apparent need for more than eight bits therefore depends on uniform spacing. The five-bit construction uses the complete set of paired training inputs. It can assign different codes to the two orders without teaching a predictor which action response goes with each code. The next test addresses that gap within the training sample.

#### 4.6.4 Does better separation lead to better action forecasts?

We [fixed the comparison](forecast/Plan.md) before scoring four folds of the same 512 training nights. Both orders and actions from a night stayed together. Every fitted model received the same unordered weather information and starting temperature. Each forecast used the other 384 nights to fit its own thresholds, input scaling and quadratic ridge regression as applicable. We predicted the two outcomes 180 seconds after arrival without observing the intervening state.

Under a five-bit budget for the arrival code, adaptive bin boundaries reduced indistinguishable pairs from 252 to 30 relative to uniform bins. Mean absolute error in the action response fell only 3.9%, from 0.302487 to 0.290693. Allocating one bit to weather order and four to uniform frost bins reduced the error to 0.115585, a 61.8% reduction from uniform. The order-aware code reduced roughness response error from 0.140258 to 0.052866 and normal response error from 0.015969 to 0.006195. All predictions used the same neural material.

Both alternatives passed the [planned comparisons](forecast/README.md) against uniform bins at two and ten seconds. The adaptive code required 248 additional bytes per fitted threshold table. The order bit exploits the two possible histories in this generator. These data show a benefit from explicit chronology for this predictor. They establish neither a minimum state size for arbitrary histories nor transfer to new weather families.

A [post hoc direction check](forecast/Signs.md) exposed a limitation. Giving the two resolved signs equal weight, the five-bit order-aware predictor scored 79.7% correct against 50% for always predicting positive. It identified 465 of 486 positive interactions but only 14 of 22 negative ones. Adaptive bins identified 17 of the 22 negatives. On the four unresolved nights the order-aware model had a larger mean absolute interaction error than either five-bit alternative. These are descriptive counts from the same nights.

#### 4.6.5 Does the forecast rely on weather order alone?

The five bits cover only the arrival code. Each weather-aware regression also has 19 numbers outside this budget. Given the initial temperature, three six-field blocks in canonical order and the order flag, one can [recover the entire exported forcing sequence](chronology/README.md) without the arrival reading. The reading can make the mapping easier for a quadratic predictor even if a deterministic replay could derive it. The study does not demonstrate a five-bit simulation or an information requirement for four additional bits.

In [matched input controls](chronology/README.md), a predictor given weather and order without the arrival reading predicted a positive interaction on all 512 nights at two seconds. Adding the four-bit reading reduced mean absolute interaction error from 0.3014 to 0.1906 and recovered 14 of 22 negative signs. Eight negative cases remained wrong. At ten seconds the same comparison reduced error from 0.3089 to 0.1987. Both registered material interaction errors fell at both steps.

Reversing just the order flag at evaluation raised the two-second error to 1.3768. This tests dependence on an input that can conflict with the observed frost. The controls reuse the original training nights and do not identify the physical effect of reversing the weather.

The [post hoc weighting check](chronology/Accuracy.md) found that adding the reading reduced the number of correct signs by seven at each step. At two seconds the negative group needed more than 6.36% of the weight for the reading to help sign accuracy, compared with its observed share of 4.33% among resolved nights. Balanced accuracy gives it 50%. On the four unresolved nights normal interaction error rose slightly at two seconds.

#### 4.6.6 Can a shading error offset a forecast error?

We [held each forecast fixed](cancellation/README.md) and compared three materials against analytic shading at the replayed states. At each registered location let S denote the signed interaction error from forecasting the states with the analytic material. Let R denote the change in interaction when substituting a fitted material at those forecast states. The change in squared error is ‖R‖² + 2 S · R. A negative cross term can offset the residual.

The cross term averaged below zero for the normal vectors in all eight combinations of two forecasts, two fitted materials and two replay steps. In six it outweighed the squared residual. Yet mean Euclidean distance increased in all eight. For example, without an arrival reading at two seconds, the network reduced mean squared distance by 0.393% while increasing mean distance by 0.386%. In that comparison, 293 of 512 nights had larger squared error.

All eight roughness cross terms were positive on average. The table and network kept the same rank by squared residual and total squared error within every comparison. These small shifts on synthetic training nights illustrate why an aggregate rendering score cannot establish that the underlying state improved.

#### 4.6.7 Can an excluded label affect its own prediction?

In a separate [runtime check](availability/README.md#checking-the-defrost-predictor) we exercised the defrost predictor on invented inputs. For each fold, we replaced the post-arrival labels of all 128 excluded nights with zeros. Predictions on those nights agreed with the originals within 10⁻¹⁰ in all 24 fold and output comparisons. Each output changed on at least one other night per replacement. This tests label isolation for one input adapter and perturbation. It does not establish that future weather is predictable or supply evidence of accuracy on new nights.

#### 4.6.8 Which surface patterns recur?

We [traced the assignments](availability/Transfer.md) separately from forecast accuracy. All four evaluation phases were absent from the 24,576 calibration inputs used by both material fits. Within the 512 nights, each phase recurred in every forecast fold but only at one set of 64 coordinates. The four evaluation paths agreed on the assignments for all 2,048 branches.

![Night assignment by forecast fold and by sampling grid. Each grid appears with only one surface phase.](availability/assignment.svg)

A [proposed design](availability/Crossing.md) keeps the original cell and adds a random alternative phase, an independently chosen alternative grid and their combination. Weighting these four cells in the ratio 1:3:3:9 targets the equal-weight mean over all 16 combinations in expectation. Exact enumeration verifies the weights. No additional material outcomes were scored.

### 4.7 Which observations are eligible?

A [synthetic metadata check](observability/README.md) held history, physical state, geometry, light and exposure fixed while varying either the shader or the camera. It recovered the shared point in all three positive fixtures, withheld scores for six pairs without shared visible support and rejected 23 invalid comparisons. One constructed pair contained five anchors per view but only one eligible positive correspondence. Missing depth at that point left no basis for scoring stability. These are interface checks. They establish neither the visibility of real ice detail nor the visual quality of the renderer.

#### 4.7.1 Can an apparent match conceal a wrong action response?

A [constructed intervention check](intervention/README.md) paired two branches that differed only in a final heater command. We required the same initial-state identifier, ordered forcing, time steps, camera and anchor positions. An independent reference list fixed the scoring locations before the candidate outputs were read. One of eight deliberately varied points supported a joint comparison. A perfect copy, a missing response and a reversed response produced the expected signed-effect errors. Four incomplete or invalid candidate outputs withheld the joint mean without changing eligibility.

At the points that had cleared, we deliberately inserted two stale thickness predictions. Both disappeared after masking. The joint error remained zero, while the mean absolute error in the signed physical effect across all eight locations rose to 0.125 mm. This example checks that the evaluator exposes mistakes outside shared support. It estimates no failure rate for a learned model. The solver, material and camera still need an independently recorded intervention.

We also [changed only the material values](intervention/ClearMaterial.md) at three clear endpoints. The thickness check and joint score stayed perfect. In two examples, one normal was wrong before masking and one afterward. Tracking the endpoints showed that the error persisted in one example. In the other it disappeared at one anchor and appeared at another. These are constructed buffer values with no rendered images. A [storage test](intervention/Roughness.md) found that direct comparison of UNORM16 roughness values misclassified 131,010 of 4,295,098,369 ordered grid pairs. A rule using only the stored pair and the known grid can attain the minimum of four errors when a decision is mandatory. This depends strongly on the grid. With [one extra source bit](intervention/Resolution.md), guaranteeing zero errors from the codes requires deferring at least 4.61% of source passes on the finer grid.

On the [registered synthetic patch](intervention/PatchDecision.md), comparing the eight-bit lookup prediction with an eight-bit reference gave 159 wrong roughness decisions across 3,488 comparisons. Rounding only the prediction gave 2,952. Rounding both can hide error through cancellation. Bounding the original values instead of subtracting the decoded numbers left every comparison undecided at eight bits with both values rounded. At sixteen bits the same test deferred 63. Saving [one flag for each deferred comparison](intervention/PatchBits.md) preserved all lookup decisions in eight extra bytes, excluding the two stored arrays.

#### 4.7.2 Can a depth lookup obscure a contact?

On a [constructed plane](ray/README.md), substituting the nearest pixel depth for depth at the projected anchor falsely rejected all 48 unobstructed tilted poses at the synthetic tolerance. Interpolating reciprocal axial depth recovered all 48. But a narrow foreground strip fell between samples. Matching surrounding face IDs admitted all 16 hidden points in that scene. With independent knowledge of geometry we could abstain at every boundary, also excluding 80 visible points across two boundary scenes. The same four samples alone cannot certify visibility.

We then compared one prescribed scrape to an untouched branch through thaw and later record removal. Direct event predicates agreed with all 48 branch replays using one, two, four or eight partitions. At nine seconds the two branches had distinct normal and roughness outputs. The nearest-depth control left just 16 of 64 clear views eligible to inspect that transition. Four deliberately premature evictions caused state errors that disappeared after masking. This test gives no evidence about actual renderer noise or realism. Its synthetic action is a binary change at one point.

#### 4.7.3 Would matching coverage detect an action in the wrong order?

We [constructed a spatial test](footprint/README.md) in which an elliptical stamp and a partial wash occurred in opposite orders. All 64 replays matched a separate scalar formula, including release before eviction. At eight seconds both orders supported film at the same 149 of 221 positions. Yet 41 positions differed by 0.25 mm. Over shared support the mean absolute roughness contrast was 0.03114 and the mean distance between unit normals was 0.00387. At ten seconds shared support fell to 110 points, changing the denominator of both measures.

Keeping the ten-second state after full removal caused 220 raw errors across 442 branch endpoints. With the authoritative mask, none changed the final material. With the deliberately stale predicted mask, all 220 did. These are injected errors on an unobstructed synthetic plane. Equal coverage can hide a failure to retain order, and exact output after clearing can hide a failure to release state. No comparison with real footprints or perceived image quality follows.

#### 4.7.4 Can a mean reverse direction without a local increase?

We [decomposed the change](support/README.md) on the same synthetic footprint after seeing the earlier means. Between eight and ten seconds, absolute roughness contrast rose by 0.009061 when averaged over film shared by both orders at each time. Removing the 39 departing points from the early sample contributed +0.011041. Within the remaining 110 locations the mean fell by 0.001981, with 41 decreases and no increases. No points entered. The normal vector distance behaved differently, rising at 22 retained points and falling at 19. We therefore report changing membership separately from comparisons at common locations. After release we withhold comparisons requiring shared film.

#### 4.7.5 Can the shared film disappear before the action effect?

We [held the wash time fixed](contact/README.md) and compared a stamp with its omission at 221 registered sites. Twelve seconds after the start, the control had cleared. Film survived at 56 stamped sites. A shared-film material score was unavailable even though the mean thickness difference was 0.071267 mm. A predictor that omitted contact had an endpoint error of 0.035633 mm across both branches and a signed-response error of 0.071267 mm over all sites. Both branches cleared at 14 seconds. The contact record persisted until 16 seconds.

At 12 seconds the fitted table had lower roughness and normal response errors than the network against the analytic material. On the 56 sites with unequal support, roughness errors were 0.000019 and 0.000264 respectively. The network given the unstamped state in both branches had roughness response error 0.116410 on those sites. We therefore report unequal support separately even when there is no shared film. This example uses a prescribed deposit on a fixed plane. It does not validate contact physics or visual realism.

#### 4.7.6 Can a successful restart conceal premature loss?

We [advanced record eviction](restart/README.md) from 16 to 10 seconds while keeping the removal schedule fixed. In one run eviction removed only the record. In another we deliberately rebuilt the field without the deposit at eviction. All 624 restarted branch comparisons agreed with uninterrupted execution under their own policy, including the faulty one.

At 12 seconds neither early-eviction run retained a record. Only the first retained the thickness difference at 56 sites. Relative to ordinary retention, reconstruction without the stamp lost 0.071267 mm of mean absolute response across the plane. The roughness and normal response errors were 0.029496 and 0.004114 using the same frozen network. All three errors vanished at 14 seconds. This fixture shows why a restart check needs an independent comparison across storage conditions before removal. It supplies no measured collision or engine failure rate.

#### 4.7.7 How do we distinguish contact release from effect loss?

We [tested four synchronized records](contact/Evidence.md) for one invented site, crossing a hit or miss with ample or limited storage. In the ordinary case, pressure and clearance bracketed contact release between seconds 3 and 4. Limited storage evicted the trace at second 6. Under ample storage the response was last resolved at second 8. Three subsequent readings at or below the declared threshold supported a loss bracket between seconds 8 and 9.

Adding 0.04 mm to both limited-storage branches changed all seven measurements in each branch from second 6 onward but left their difference unchanged. Reversing the response preserved its magnitude. We therefore retain branch levels and the signed effect independently. These are constructed records. No actual collision or physical clearing was observed.

#### 4.7.8 What if a visit was missed?

A [separate test](contact/Intervals.md) preserves every planned visit and lets each missing value be either resolved or quiet. In one invented record an obscured visit at tick 5 left two possible final brackets, (1, 4] and (5, 8]. A rebound could have occurred at that visit. The reverse scan agreed with exhaustive completion in 19,680 schedule and observation cases and with the original rule on all 510 complete unit-clock cases. These counts test an algorithm. They do not estimate how often field observations miss a rebound. A [shared reference error](contact/Offset.md) can restrict which completions are feasible.

#### 4.7.9 What if every visit shares the same reference?

One common reference can rule out combinations that look possible visit by visit. In the [bounded offset check](contact/Shared.md) this narrowed the possible decisions in 5,336 of 9,330 constructed records. Fixing the offset at zero gave agreement throughout. No survey errors were estimated.

### 4.8 Does a cheaper state estimate preserve material accuracy?

Reducing the exposure grid from 4,096 to 128 candidates cut the isolated query from 12,297 to 393 physical event steps including replay. On the [same training storms](inverse-cost/README.md), the increase in thickness error averaged 0.000180 mm (paired 95% interval 0.000100 to 0.000274). The upper endpoints for the mean roughness penalty were 0.0000546 for the network and 0.0000568 for the table. Both exceeded the engineering allowance of 0.00005. We therefore retain the denser baseline. The synthetic tolerances were set with knowledge of prior training results. No inference about visual detectability or real-time speed follows.

### 4.9 Could time integration explain the apparent benefit of history?

We [changed the reference calculation](integration/README.md) while holding pre-skip observations and predictions fixed. With the same 96 training storms and 4,096 candidate exposures, three readings reduced mean thickness error by 0.009638 mm relative to one reading under the continuous reference and by 0.009637 mm under two-second replay. The improvement relative to fixed exposure also persisted. In still air the two observation histories gave identical estimates under both references.

Under wind, six of 3,072 endpoints changed their packed frost byte. None switched between active and inactive support. The dense history fit's neural roughness error shifted from 0.00053535 to 0.00053614, and the corresponding table error from 0.00035208 to 0.00035365. Both materials received the same reference coverage within each comparison. These checks address numerical sensitivity within the same model. They leave the effects of misspecified physics, noisy forcing and motion in real images unresolved.

### 4.10 Do the history and cost results extend to new storms and sites?

We fixed the [comparison rules](development/README.md) internally before generating 96 new development storms in the same weather family. The 16 new sites were disjoint from the training sites and both search grids. The preflight reproduced all 144 training means. Two serial development runs agreed on every storm-level score digest. We resampled whole storms with both orders, wind conditions, sites and surface locations kept together.

In wind, using three readings in the dense physical fit reduced thickness MAE from 0.015803 to 0.005156 mm, a 67.37% reduction. The paired history-minus-last estimate was −0.010647 mm (95% interval −0.018010 to −0.005493). The fixed-exposure control scored 0.076756 mm. The gains persisted with the two-second reference. In still air, both histories gave the same thickness error of 0.069540 mm. Wind made the unknown shelter parameter observable in at least some histories.

The signed effect compares wet-first with dry-first thickness at each site. In the [dense search results](development/results.txt), its mean absolute error fell from 0.001743947 to 0.001535617 mm in wind. Dividing the decrease by the one-reading error gives 11.95% with the continuous reference and 11.92% with the two-second reference. Both gains were zero in calm air. These descriptive percentages use a different denominator from the 67.37% endpoint result. The storm interval above applies only to the endpoint difference.

With true coverage, three readings reduced neural roughness error from 0.000695 to 0.000363 and mean normal error from 0.01601° to 0.01381°. The table scored 0.000195 and 0.00854° under the same history. Both material errors are relative to the constructed analytic target. This experiment provides evidence that earlier observations can help a physical estimator. It provides no measured advantage for a learned estimator.

The 128-candidate history fit passed [all six development margins](development/README.md). Relative to 4,096 candidates it increased thickness error by 0.000248 mm and signed order-effect error by 0.000049 mm. The upper endpoints for the roughness penalties were 0.0000307 and 0.0000318 for the network and table, respectively, below the 0.00005 allowance. Both [training roughness intervals](inverse-cost/README.md) crossed this allowance. We keep the cheaper fit as a candidate and the dense fit as a reference. These engineered thresholds establish neither perceptual equivalence nor a measured speedup.

An [absolute error decomposition](development/Shared.md) explains the difference in gains. When both predictions miss in the same direction, subtracting the two orders cancels the smaller error magnitude. Otherwise it cancels none. Mean endpoint error equals this average shared magnitude plus half the mean absolute error in the signed order effect. In wind, the shared magnitude fell by 10.542 µm out of the 10.647 µm endpoint improvement. This accounts for 99.02% of the reduction under either reference. The percentage describes aggregate errors. The published summaries cannot supply a paired storm interval for this share or for the order improvement with additional history.

### 4.11 Which decisions does the evidence support?

The [protocol](PROTOCOL.md) asks whether a learned component improves the response to an intervention, preserves it through a skip and remains useful in motion. Here the reference states come from simulations and the material targets from analytic functions. Independent numerical checks test those calculations. We have no independent measurements of natural ice or of perceived realism.

| Question | Evidence and decision | What would settle the remaining question? |
|---|---|---|
| Does memory help? | In [96 development storms](development/README.md), earlier observations helped a physical exposure estimate in wind. In [128 pond development pairs](transition/README.md), a learned update improved rime but increased weather-order error. Retain the physical controls. | Compare learned and physical updates with the same partial observations on unseen storm families and surfaces. |
| Should the renderer retain two possible drying histories? | [Averaging the extremes](contact/TransferResults.md) reduced worst-case normal error with the exact material and increased it with the network at all 13 primary positions. Four distinct sets of histories account for those positions. The table improved at four positions and lost at nine. | Compare the same rules under independently measured response maps. Check whether the numerical difference matters to viewers before assigning a storage budget. |
| Does a steadier physical prediction yield steadier shading? | [Six corrections](penalties/README.md) used 164 previously inspected pond pairs with reference starting states and coverage. More interaction weight reduced thickness drift but increased both material drifts. [Refitting after each deletion](deletion/Results.md) reversed at least one eight-bit material comparison in 38 cases. The uncorrected solver had lower thickness response error than all six fits. | On new histories, separate update timing from observation timing and measure coverage errors as well as the signed response. |
| Did the action matter? | [Idling with automatic defrost](interaction/README.md) had a weather-dependent effect. In a [prescribed stamp](contact/README.md), film remained at 56 sites when no sites were wet in both branches. Keep sites where only one branch retains the effect. | Isolate the action at a matched starting state. Verify actual contact, removal and record eviction separately and compare resumed with uninterrupted replay. |
| Does neural shading add value? | On the [windshield histories](lookup/README.md) the table had lower error on all four measures with reference states. On the [fixed input grid](penalties/Choice.md) the table better reproduced roughness drift and the network better reproduced normal vector drift. Keep both controls. | Test held-out lights and camera paths against independent observations. Distinguish endpoint angles from errors in normal changes and include blind judgments. |
| Can the reference distinguish two materials? | On the [synthetic film](shift/Results.md), both methods beat omission for every shared shift up to 2.5 mm per axis at eight seconds. Either could win on each channel considered separately. | Measure registration uncertainty independently. A strict ranking requires the same winner throughout that range when both methods face the same reference. |
| Can one offset give the same winner throughout? | The [table won all four comparisons](shared-shift/Results.md) at zero offset. It retained that lead on about 0.005% of the shared translation square. | Keep registration linked across channels and times when calibration errors are shared. Report the size of the region supporting each joint ranking. |
| Does it run faster? | The [smaller search](development/README.md) passed six development tolerances. Counting solver steps gives no frame-time estimate. | At matched quality, measure skip time including event collection, median and p95 frame time, peak memory and storage per surface. |

The three drift percentages for thickness and eight-bit materials in the main abstract compare the higher weight with the lower weight in §4.2.3. For each channel we divide the change in RMS drift by that channel’s original RMS drift, using the [higher-precision report values](penalties/weather.txt). The three percentages describe sensitivity to timing within each channel. They cannot be added or used to rank visible impact.

## 5. Evaluation still required

The [proposed experiment](PROTOCOL.md) compares predictor and renderer independently, then together. The decisive outcome would be improved realism with correct physical contrasts, stable moving views and a measurable cost advantage over competitive alternatives. A negative result could show that an ordinary solver with neural shading is preferable, or that physical material control already accounts for the apparent gain.

### 5.1 Separate elapsed time from physical history

The [UCL flash dataset](https://doi.org/10.5522/04/27284520.v1) offers a potential independent check on the appearance of melting ice. Our [directory audit](flash/README.md) identified 100 prepared JPEGs in one ice sequence. Only archive metadata has been inspected. File numbering alone gives no time calibration. The [proposed image diagnostic](flash/README.md) reserves a contiguous interior window with buffers and compares elapsed-time interpolation with a static per-pixel mean and the nearest available observation. It requires stable references and checks for camera movement, exposure drift and clipping before evaluating images. A single evolving view cannot isolate changes in geometry, transmission and reflectance, or establish that a model responds correctly to altered weather or player actions.

We [tested timing and directory checks](flash/README.md) with constructed inputs, including nonmonotonic timestamps, missing fields and duplicate file contents. A clock conflict suspends interpolation in physical time. If time is missing, a separate rank-based analysis requires independent evidence of ordering. File numbers alone cannot supply a reliable time interval. Recorded exposure and flash settings also require verification against stable regions of the image before we can attribute brightness changes to material evolution.

A [synthetic check](highlights/README.md) illustrates two ambiguities in this diagnostic. A changing response under constant light and a fixed response under changing local illumination produced identical observations, including an unchanged reference panel. Interpolation beat the better control by 0.008774 in mean absolute linear intensity error in both cases. Uniform illumination drift moved the reference panel by 0.019325 on average even though interpolation predicted it perfectly. Using frame rank in place of the irregular clock introduced 0.001777 error in the changing response case.

A transient confined to the unobserved interval left the fitting data unchanged. All three methods missed it and tied at 0.003906 mean absolute error. An unchanged surface also gave a tie, with zero error. A relative gain therefore needs the absolute errors and a separate check for lighting drift. Attribution to a player action requires matched histories, and surface interpretation requires independently constrained illumination and geometry. These are constructed examples. No camera measurements entered the comparison.

#### 5.1.1 A highlight on lake ice can exceed the detector range

[Leshkevich et al. (1990), instrumentation and site description](https://doi.org/10.3189/S0260305500008478) report a day on a northern Michigan lake with refrozen slush over clear ice. The surface looked matte after overnight frost. The observers noticed a thin film of water later in the morning. Their measurements include directional changes in reflected light as both illumination and the surface evolved.

Three details affect how we could use such observations.

* **Clipping.** The authors report saturation around the specular direction and rescale peaks for display in Fig. 2. A plotted peak cannot provide an uncensored radiance or a fitted roughness coefficient. They observed saturation even early in the day at a grazing view.
* **Spatial support.** The reported footprint grows from about 0.95 m² at nadir to 83 m² at 75°. Each reported direction averages two repeats at each of three nearby positions. This is a patch measurement. It cannot track one frost feature from view to view.
* **Time and light.** The instrument scanned in 11 seconds, and the diffuse fraction of incident light changed during the day. Matching solar elevation alone would still leave illumination and surface history entangled. [Field observations of snow albedo](https://doi.org/10.3189/S0022143000006456) also show morning and afternoon differences at similar solar elevations. Broadband snow albedo and a directional ice measurement are different observables.

Use the lake study to motivate a measurement design. Record the same patch under controlled illumination at matched view angles and monitor the incident field. Use a calibrated short exposure alongside the main exposure, checking registration and stationarity first. Preserve saturation flags and any valid one-sided constraints. Keep clipped observations outside the existing point-error comparison. A [separate instrument check](calibration/Clipping.md) asks when a signed effect might still be resolved. We used the published methods and qualitative observations only. No plot values were digitized or used to fit the shader.

#### 5.1.2 Does a clipped reading always lose the direction of change?

A [separate ideal sensor check](calibration/Signs.md) identified 488 strict interaction signs in 1,296 constructed tuples with one exposure. Adding a compatible half exposure raised this to 990. Treating the original saturated values as exact instead reversed 60 signs at fixed panel values. The distinction matters for directional highlights. A one-sided constraint can sometimes settle which action response is larger while leaving its magnitude unbounded.

#### 5.1.3 A recording can reveal when freezing ended

[Tavaststjerna, Picken and Garcia (2024), §2 and Figs. 3–4](https://doi.org/10.1021/acs.langmuir.4c00323) studied freezing on modified glass under controlled humidity. They compared surfaces with and without a deposited droplet and repeated each measurement at least three times per sample. Thermal imaging tracked the spread of freezing. The authors distinguish intervals between snapshots from time to onset.

The stopping rule matters for forecasting. Recording began shortly before cooling and ended one minute after the freezing event had been observed to cross the surface. If raw timestamps preserve that rule and the cooling start is known, elapsed recording time after cooling minus one minute estimates the observer's completion time. Even a timestamp from early in the recording can encode that duration if divided by the length of the complete clip. This is a risk in repurposing recordings for forecast evaluation. The authors were measuring events and did not claim to forecast them this way.

The 4TU dataset listing for this study describes thermal videos. We could consult the indexed catalogue description and the [paper](https://pure.tudelft.nl/ws/portalfiles/portal/212184409/tavaststjerna-et-al-2024-role-of-molecular-water-layer-state-on-freezing-front-propagation-rate-and-mode-studied-with.pdf) but could not verify the archive contents or clocks. No videos were accessed. Before using any clip, verify whether it is trimmed, establish cooling start independently, and distinguish onset, local arrival, isolated freezing and completion. Keep all repeats of a physical slide together. Test transfer to a new surface treatment separately from a repeat on the same treatment.

Such measurements could challenge the timing of a predicted freezing front. They cannot directly validate visible roughness, registered shading normals or an effect of reversing weather order. We [specified a time-input check](availability/Stopping.md) using invented records only.

#### 5.1.4 A forecast without any thermal information

In the [invented recording check](availability/Duration.md), all 549 causal prefixes were identical. A fixed guess missed by 15.25 seconds on average. The final timestamp, full padding mask and duration-normalized early timestamp each reduced that error to 1.33 seconds by revealing when recording stopped. This advantage came entirely from future information.

### 5.2 Can the instruments resolve the physical contrast?

We propose [separate calibration of six measurement channels](calibration/Plan.md). We group repeats by storm family, surface and camera path. For each configuration we add an encoding allowance to the largest null residual among fitting groups. Independent development groups must keep every null within that bound and resolve known perturbations in the expected direction. We then select eligible points using reference evidence alone. The same points apply to every candidate. Missing predictions on eligible points remain failures.

Within each branch we check geometry against axial depth and projected location. Across matched branches we track the signed physical contrast, normal angle, roughness change and image contrast separately. A point can show a physical response without a detectable image change. Disappearing ice belongs in a coverage comparison. A point that is clear in both branches can still expose a stale prediction before masking. The [offline controls](calibration/README.md) exercise these distinctions on invented values only. Real measurement bounds and visual significance remain unknown.

#### 5.2.1 Does a clear surface reset the physical state?

In [two flat brass examples](interaction/Carryover.md), the second frost mass exceeded the first by 19% and 23%. The undrained fractions of the first mass were 17% and 22%, respectively. A conditional mass balance leaves only 2% and 1% under an assumption of no additional exchange during melting. Neither difference identifies a change in deposition. A separate post-melt weighing would allow a test of both retained mass and subsequent net addition.

#### 5.2.2 Does measurement order bias the interaction?

Under a [constructed sequential weighing protocol](interaction/Readout.md), none of 14,424 orders through three passes both matched the specimens’ mean read times and cancelled common additive quadratic drift in the weather-by-action contrast. A four-pass order met both conditions. Allowing one specimen to change during the readout reversed the net interaction in a negative control. The design therefore requires independent evidence of stability during each readout.

#### 5.2.3 Which frost measurements share a source?

A check on density can reuse the same thickness error it is supposed to catch. The acquisition methods below differ in what they can establish about a particular patch.

| Source | Measurement | Limit on a paired comparison |
|---|---|---|
| [Rahman (2013), pp. 73–74](https://www.ideals.illinois.edu/items/45554/bitstreams/134940/data.pdf) | Side images every 15–30 minutes and corresponding mass readings. Mean thickness enters the volume used for density. | Mass adds information to the profile. Calculated density is a transformation of these measurements. A side profile can also miss early spatial variation. |
| [Niroomand, Fauchoux and Simonson, §2 and Eq. 6](https://doi.org/10.1115/1.4040989) | A plate for thickness and four others for mass at successive half-hour times. Profile roughness uses the thickness trace. Density divides mass per area by thickness. | The measurements can characterize a treatment under repeatable conditions. They cannot establish the local mass history of the imaged plate without a transfer assumption. Geometric roughness and optical lobe width also require distinct calibrations. |
| [Inaba, Otake and Nozu (1992), §2](https://doi.org/10.18926/15425) | A scale, micrometer and photographs, with continuous reflected heat flux during defrost. To separate water from ice, part of the melting layer was scraped off and centrifuged. | The sampled material cannot subsequently supply an undisturbed trajectory. A heat flux reading integrates light and does not give a registered normal map. |
| [Matsumoto, Uechi and Nagasawa (2018)](https://doi.org/10.1299/jtst.2018jtst0014) | X-ray microtomography of frost on a 6 mm diameter surface using 600 projections in 45 seconds. | A scan has temporal support. A test on a changing patch needs a bound on motion or growth over the scan before comparison to an instantaneous prediction. |

Keep a record of the specimen, spatial support, time interval and source readings behind each target. Where sampling destroys a patch, allocate separate specimens for later times and report treatment effects instead of claiming to track that patch. For a registered shading test, reserve independent directional images and keep the specimen out of training. None of these methods by itself validates the effect of reversing weather history on an attached normal. This audit uses published methods only.

A [profile calculation](hodge/Profile.md) shows what an amplitude measurement can miss. At the sample count of the plate study, two invented profiles with the same height histogram differ by a factor of 70.35 in RMS slope. More information need not resolve the location of a change. On a [separate 32-sample line](hodge/Offsets.md), two profiles agree on the full signed slope histogram at every integer spacing. Their normals differ on 16 of 31 intervals. Both calculations concern geometric information. They provide no optical roughness measurements.

We [specified an arithmetic control](interaction/Derived.md) for how scoring density together with its inputs changes the weight assigned to different errors.

#### 5.2.4 Should a derived label get a separate vote?

In a [constructed log-density comparison](interaction/Weights.md), scoring mass per area, thickness and their derived density equally reversed 384 of 3,240 comparisons relative to scoring the two inputs. One predictor won despite larger errors on both measured channels. Its two errors cancelled in the density ratio. Accounting for the induced covariance recovered the two-input loss on all 81 compatible triples. These grid counts describe an explicit weighting choice. They estimate no frequency in a real experiment.

#### 5.2.5 Can a shared preparation substitute for specimen identity?

[Gallet, Domine and Dumont (2014), §2 and Table 1](https://doi.org/10.5194/tc-8-1139-2014) measured infrared reflectance twice on each snow core. Two cores shared one set of density and liquid water measurements from their preparation. A join using only those measurements could pair a wet core with its neighbour after refreezing. We [specified an exploratory audit](interaction/Pairing.md) that deliberately removes the core identifiers while preserving all endpoint measurements. The original study provides the identifiers.

The [core reassignment audit](interaction/Cores.md) recovered a mean change of 0.005892 in all 64 possible assignments. The mean absolute change ranged from 0.005942 with the recorded identities to 0.045375. A range remained after excluding the entire preparation containing the reported outlier. The difference matters for a registered material, where the change must occur at the correct site. These infrared measurements do not measure visible roughness.

#### 5.2.6 When do both forecasts face the same reference?

For a patch with uncertain registration, optimizing alignment separately for each forecast can compare errors against different observations. The [paired assessment plan](observability/Shared.md) bounds the difference in local errors over common assignments. It also tests a second ambiguity. Two individually plausible matches can imply incompatible camera poses. The [fixed-state checks](observability/README.md) still apply within each history.

In the [eleven fixed cases](observability/Bounds.md) both relaxations could erase a strict ordering. In one two-site case both errors rose by four under reassignment. The paired difference stayed at −1 while the separate bounds extended to +3. In another case pooling edges permitted a complete comparison even though neither pose did. The observed failures concern assumptions about correspondence. They establish no failure rate for a real camera.

### 5.3 Can an unseen light expose a reversed history response?

We [constructed two pairs](relighting/README.md) at a fixed site with known illumination. The first pair has opposite shading tilts. The second has two highlight widths chosen to agree at the original light elevation. Exchanging the branches incurred zero image error under both initial lights. Changing only elevation revealed the width error and missed the tilt error. Changing only azimuth revealed the tilt error and missed the width error. Changing both gave absolute errors of 0.529052 and 0.252000 in the signed tilt and width intensity contrasts, respectively. These are unitless values from an artificial response function.

The [proposed test](relighting/Plan.md) therefore requires the lighting arrangement to resolve known changes in each claimed channel on independent calibration samples. At shared visible sites we compare signed contrasts and absolute branch errors under lights excluded from fitting. Reference state isolates the material comparison. Repeating with predicted state measures how physical errors propagate. Even a successful light challenge leaves uniqueness of the underlying material unresolved.

#### 5.3.1 Does matching the display processing protect the material ranking?

A renderer can retain earlier illumination even at a perfectly registered site. [Schied et al.](https://doi.org/10.1145/3233301) estimate temporal changes to reject such history. Our [fixed-view comparison](display/Plan.md) asks whether applying the same temporal blend to all three streams preserves the ranking of two material errors. One candidate flattens the shading normals. The other changes the highlight width. We also test the stronger case where both individual frames favor the same candidate.

The [matched filter test](display/README.md) reversed the instantaneous ranking for some history weight in 46 of 81 light pairs. In 30 of those, both individual frames favored the same candidate. Opposite signed errors can cancel before scoring. This motivates separating a linear current-frame measurement from a display comparison with specified history.

Sampling just four weights [missed 11 of those 46 pairs](display/crossing_support.txt). With [repeated identical lighting](display/Settling.md) and rounding after each half blend, even 64 draws could leave two possible bytes at every sample. But if all models began with their own rounded responses to the same light and experienced the same sequence from this nine-light set, eight repeats of the final light preserved every strict winner. The comparison can settle while the bytes still depend on history.

#### 5.3.2 Can the instantaneous ranking be recovered from displayed images?

[Reversing a pair of lights](display/Reverse.md) can leave two different rankings compatible with the same observations. With three lights and a blend weight unchanged by reversing each pair, the six second frames recover the three instantaneous intensities exactly. A fourth light can reveal inconsistent pair sums. We also construct an asymmetric blend that passes every such check while changing one inferred intensity. Independent calibration of the history response remains necessary if this method is used instead of direct measurement.

#### 5.3.3 Does display history alter the windshield comparison?

The [balanced light protocol](display/Balanced.md) returns to the 512 previously examined synthetic nights. It asks whether changing the preceding illumination can reverse the ranking of the two forecasts or the ranking of the table and neural materials. Each comparison assigns every light exactly once as a predecessor and uses one assignment for all nights. A bound between sampled history weights distinguishes a stable ranking from an unresolved one.

The [full comparison](display/Order.md) reports all 24 decisions. A previous-frame weight of just 1/64 could switch the preferred material for one forecast under the four outside lights. The error gap was less than 0.000003 in magnitude on both sides of this reversal. The comparison does not set a visibility threshold.

#### 5.3.4 What if different sites retain different lighting histories?

The [local mixture design](display/Mixtures.md) allows different sites on the same night to combine different lights. A maximum error gap at a site needs at most two lights when processing is shared across branches. The design also bounds how much that conclusion could change if defrost and parking lead to different history weights.

The [site-specific comparison](display/Local.md) found attainable gaps on both sides of zero in all 24 cases. The stress test uses error information to choose a separate lighting mixture at every site on every night, while sharing it across the four branches. These extrema do not establish a failure rate for adaptive rendering.

#### 5.3.5 Does a reversal require mixing lights?

The [sharing protocol](display/Sharing.md) separates a single choice of lighting for the whole study from choices per night and per site. It tests what can change by selecting a single direction without mixing frames and bounds what can change under a common mixture.

The [scope comparison](display/Scope.md) found that any fixed mixture within a light group preserved all 12 forecast rankings. Giving each night its own single light chosen from the errors could reverse all 12. With forecast states, all eight material rankings were reversible even with one light shared across all nights.

#### 5.3.6 Would random light selection preserve the full comparison?

An assignment chosen from the errors can produce a reversal without showing how often a randomly chosen direction would do so. The [sampling design](sampling/Plan.md) compares one draw for the entire study, one per forecast fold and one per night. It conditions on the same responses and measures uncertainty from selecting lights alone. The [random light comparison](sampling/README.md) found no forecast reversals in either enumerated design. At least one material ranking reversed in 43.75% of global and 72.47% of fold assignments.

#### 5.3.7 Can we show that nightly material reversal risk exceeds 5%?

The [moment calculation](moments/Plan.md) specifies a lower bound for a strict reversal, complementing the upper bound on a reversal or tie. The test uses the same random lighting design. Its [arithmetic fixtures](moments/witness.py) use small artificial distributions alone. The [nightly material lower bound](moments/README.md) exceeds 15%. A fresh random light each night cannot preserve all 12 material rankings with 95% probability here.

### 5.4 A candidate for a fixed-view lighting test

The [Columbia STAF release](https://www.cs.columbia.edu/CAVE/databases/staf/STAF_doc.html) provides a different kind of evidence from the flash sequence. The [drying rock](https://www.cs.columbia.edu/CAVE/databases/staf/download.php) has 11 reported times under six lights at one view. [Gu et al., §4.2](https://www.cs.columbia.edu/CAVE/publications/pdfs/Gu_TOG06.pdf#page=4) used all lighting and viewing directions to estimate specular parameters. Those fits could leak information about an excluded light. The [format notes](https://www.cs.columbia.edu/CAVE/databases/staf/STAF_format.html) also identify the rock as lacking a temporal factorization for specular strength and roughness.

Our [documentation review](staf/README.md) proposes withholding one direction throughout the sequence and comparing predictions from the five other observations in each sweep. Calibration, registration and stability during each sweep remain unverified. This could test directional prediction during one drying run. The release alone cannot establish time-skip accuracy, intervention effects or stability under camera motion. We have evaluated no rock images.

The [dome directory check](staf/README.md#calibration-directory) found 13 camera 7 paths across 12 calibration labels. Neither the paths nor the guide established a unique calibration for the rock. We therefore checked a geometric condition that holds for every camera direction for which the half vectors are defined.

For any five retained lamps let L collect their unit directions at one site. Each unit half vector is the normalized sum of a light direction and the common viewing direction. Multiplying each half vector by its original length and subtracting the mean removes the viewing direction. As those lengths never exceed two, half the smallest singular value of centered L [bounds the smallest singular value of the half-vector matrix from below](staf/Geometry.md). This bound was positive for every exclusion at the coordinate origin. Allowing displacement by 1% of the nearest retained lamp distance left a positive guarantee in only two of six folds. At 5% the bound was inconclusive for all six. These probes do not locate the surface or establish whether a tilt or roughness change is observable.

In a [follow-up derivation](staf/SharedSite.md), we constrained the five rays to originate at the same displaced site. At 1% the resulting lower bounds were positive in all six folds, with a minimum of 0.00405. At 5% every bound remained inconclusive. A [separate constructed example](staf/Geometry.md#illumination-can-remove-rows) shows that full geometric span can still leave only one or two active lighting directions after cosine clipping. These results concern geometry and measurement design. They supply no rock appearance score.

#### 5.4.1 Which acquisitions follow one surface?

[Siatou et al. (2023), Figs. 3–4 and acquisition methods](https://doi.org/10.2352/issn.2168-3204.2023.20.1.8) positioned steel test plates under a repeatable lighting arrangement. Their camera stayed fixed during each series and they used multiple exposures for the specular surface. The four corrosion levels come from plates removed at different times. Similar placement and a central crop do not turn those levels into the trajectory of one registered point. A split by level could conflate the specimen with the duration of corrosion.

Three entries in the [CHANGE catalogue](https://change-itn.eu/dissemination/data-sets/) separate other parts of the problem. We checked the Zenodo descriptions and top-level file inventories only.

| Record | Documented use | What remains unverified for this paper |
|---|---|---|
| [Saha, 7573625](https://doi.org/10.5281/zenodo.7573625) | Ceramic geometry before and after chemical cleaning | A calibrated directional image sequence and independent registration error for the treated patch |
| [Lewis, 7585220](https://doi.org/10.5281/zenodo.7585220) | Simulated coin with and without added markings, with lighting information, colour, depth and normals | A possible pipeline check. Rendered maps share their generating model and cannot independently validate physical change |
| [Luxman et al., 7315762](https://doi.org/10.5281/zenodo.7315762) | Dense metal captures for choosing lights and partial views for stitching | Repeated measurements of one tracked patch across a known change |

None of these descriptions established a full observation sequence with independent gain calibration, per-exposure timing and registration checks for both histories. This is an eligibility decision at the catalogue level. It leaves the contents of the archives open. A direction-only calibration check would need fewer inputs than an intervention test.

Even if registration were perfect, each light can observe a different instant. We [specified a timing test](contact/Timing.md) to check whether a change in brightness during acquisition can mimic a tilted normal.

#### 5.4.2 Would a timing error look like a normal change?

In the [timing check](contact/Sweep.md) the sample stayed flat while its brightness rose linearly. Eight of 24 single-sweep orders passed the four-light diffuse consistency check with a spurious tilt. Interpolating two readings per light to one time recovered all target values for every second order. Under equal bounds on temporal curvature the repeated order uniquely minimized the worst error bound. These synthetic controls require actual exposure timing and do not establish stability during any archived sweep.

#### 5.4.3 Does hiding a light reveal the timing error?

[Withholding each light](contact/Withheld.md) in the false-tilt example gave four exact predictions of the corresponding asynchronous measurements. All four missed the common-time target. This failure survives strict separation of prediction inputs and measured targets. An independent timing check remains necessary even when an excluded-light score is perfect.

#### 5.4.4 What if the solver and the lights both change order?

In a [crossed timing study](acquisition/README.md), two constructed weather histories were followed by the same 40-minute block. We changed the update schedule and the order of the lights independently. For the neural material, reversing only the lights under continuous evolution changed the measured weather response by 0.000510 RMS. With simultaneous observations the one-to-four-step solver change gave 0.001311 RMS drift. Assigning opposite light orders to the two schedules distorted this drift by about 0.000431 RMS. Averaging signed results across both assignments reduced the distortion to 0.00000106. Neither assignment reversed a sign. The comparison uses a training phase and continuous frost. It cannot quantify the effect on real ice.

#### 5.4.5 Can a smoother estimate make things worse?

In the [two-speed check](acquisition/Threshold.md), extrapolation reduced timing error for continuous frost at all three tested speed pairs. With eight-bit frost it increased error twice and tied once for each material. At quarter offsets the narrower sweep alone already matched every target byte. Combining it with a wider sweep reintroduced an error from one threshold crossing. The reference here uses the same representation as the measurements.

### 5.5 Where should the effect of a wheel track end?

The fixed stamp in §4.7 has no lateral transport. A real tread can change how water reaches nearby soil. [Jeřábek et al.](https://doi.org/10.1016/j.jhydrol.2022.128322) compared tilled plots with downslope tracks, cross-slope tracks and no tracks. They measured surface elevation at 1 cm spacing before and after simulated rain. Downslope tracks drained adjacent ground. A test that counted every physical change outside the initial imprint as a leak would penalize this mechanism.

For a future field comparison, distinguish the initial contact area from the region reached by subsequent flow. Define the latter from independent observations before scoring predictions. Check whether shading escapes the current physical support separately. Centimetre-scale terrain variation and optical roughness describe different measurements. Neither a height map nor a runoff curve alone supplies a reference for the shading response.

The [associated archive, version 1](https://zenodo.org/records/7308064) lists rainfall timing, soil moisture, runoff and sediment loss. Its file inventory identifies no paired elevation grids or registered material maps. The plots also have different initial surfaces. We treat this as evidence for the design of a control, with no field score or matched replay claim. We inspected the publication abstract and archive listing only.

#### 5.5.1 A footprint can lose its rim before its hollow fills

[Strehlau et al. (2026), §§3–5 and Figs. 4–9](https://doi.org/10.1016/j.qsa.2026.100317) followed human footprints in the Conwy estuary. At the main site they used ground control and repeated photography to align elevation models and orthomosaics. Initial observations followed individual tidal cycles. Later visits covered two cycles at a time. At a second site they used fixed pegs and phone photogrammetry.

In the cohesive mud, some raised rims eroded during the first cycle while the depressions persisted for several more. Some prints remained recognizable after six or seven cycles. The authors also report earlier losses where a thin mud layer eroded. We would measure rim relief, hollow depth and outline recognition separately. Applying one lifetime to loose beach sand would overlook the sediment differences. A count of high tides does not measure how long a given site was submerged. The duration illustration in Fig. 2 uses Liverpool tide data. It cannot establish a water-level series at each Conwy imprint.

The [published analysis repository](https://github.com/ahrc-footprints/Conwy-taphonomy-paper/tree/3cb0d3644258315afc9e17469f6e1e233394281e) contains polygon processing scripts. Its listed files do not include the repeated elevation models. Resampling each outline to 50 points cannot establish that a point follows the same grain as the surface changes. In the [paper](https://eprints.bournemouth.ac.uk/41821/1/Strehlau_et_al_2026_taphonomy_footprints_estuaries.pdf#page=5), walking establishes actual contact. The reported observations do not supply our paired miss branch, independent pressure and separation records, per-site uncertainty or registered shading targets. We use this study to specify what a comparison would need. We have no field error estimate.

For a future capture, survey the surface before contact and after release. Keep an unmarked control outside the affected flow path. Measure local water level against registered elevation and record changes in sediment or obstructed visibility. Preserve planned visits in the record even when the surface cannot be measured. A missing scan, flooded view or failed registration cannot demonstrate a vanished physical effect.

We specify a [separate observation rule](contact/Gaps.md) for incomplete surveys. The original synchronized contact test retains its complete-record requirement.

#### 5.5.2 Can a rut survey also calibrate a shading normal?

[Ferenčík et al. (2022), §§2.3–2.8](https://doi.org/10.3390/f13070976) surveyed three plots before and after selected passes of wheeled machinery. Each plot had its own machine and five markers. A total station measured the marker coordinates after pass 40. The authors used those markers for alignment. Registration error on the fitted markers alone cannot independently bound their motion between visits. A manual rod survey on the UAT plot gives a useful second measurement of volume change, but cannot validate every local slope. The HSM reconstruction failed at pass 35. That pass is missing. Pass number also cannot substitute for elapsed time since release. The data statement offers access on request. We used only the publication.

The [repeated traffic design](traffic/Plan.md) compares the same plot summaries at two observation schedules. We ask whether sampling only after every tenth pass conceals departures from a model of steadily accumulating damage. The test uses whole-plot volumes and cannot establish the time of local contact or release.

The [field comparison](traffic/README.md) found that the LKT plot was compatible with nonincreasing volume at ten-pass intervals. Using all observations required an extra 3.5 L per observation beyond printed rounding. All six combinations of plot and shape required strictly more tolerance with the denser observations. No timing of an individual contact can be recovered from these summaries.

[Which point recovered?](site-link/Results.md) In a synthetic test with three sites and four visits after release, retaining every depth without its site label left the crossing time of the deepest initial mark ambiguous in 230 of 825 histories. Identifying that site at the second visit reduced the count to 110. Knowing only the mean at every visit left 748 histories ambiguous. All three comparisons used the same monotone recovery rule. These counts depend on the constructed trajectories.

Snow offers a complementary example. [Fassnacht, Herrero and Sanow (2026), §3.1 and Table 1](https://doi.org/10.3390/glacies3010004) compared groomer tracks and the snow between them. Board profiles across these two conditions differ in orientation as well as placement. To separate the effects we would need both directions in each condition at matched locations. The [Fassnacht and Herrero PANGAEA inventory](https://doi.pangaea.de/10.1594/PANGAEA.989349?format=html) lists one coloured XYZ swath at 09:56 UTC on 19 April 2024. The four piste board photographs span 10:40–10:48. The index establishes neither simultaneous observations nor a before-and-after sequence of the same tracked patch.

The XYZ row reports 26 mm native resolution. The [archive description](https://doi.pangaea.de/10.1594/PANGAEA.989349) describes about 15 mm, while the article describes interpolation onto a 10 mm grid. Grid spacing cannot settle the native sampling question. A future comparison needs the actual sample positions and spatial support, separate registration checkpoints, and calibrated illumination. Neither an RGB triplet nor the aerodynamic roughness used for sublimation supplies an optical roughness label. We inspected the inventory and methods only.

We propose a [geometric control](contact/Slopes.md) for these comparisons. Before attributing brightness change to a material, ask how much change a fixed diffuse surface could exhibit solely from uncertain, measured slopes. Use the same physical spacing at both visits. Keep the engine surface fixed when scoring the learned shading correction.

#### 5.5.3 How large a light change could relief explain?

In a [constructed diffuse example](contact/Relief.md) changing one height decreased brightness by 0.390879 at constant gain. Independent slope uncertainty allowed a change anywhere from −0.716072 to zero. Two exact methods agreed in 5,850 checks. Testing only the extreme pairs of slopes would have understated the maximum in 840. These are checks of a geometric control at a declared spacing. They cannot determine microscopic roughness or a learned correction.

#### 5.5.4 Could individually plausible measurements be inconsistent together?

Under [four opposed calibration lights](contact/Opposed.md), all 625 invented observations in the widest slope box admitted a solution for each opposing pair separately. Requiring one normal and one diffuse gain across the four lights ruled out 274. A second method using polytope vertices agreed on all 1,875 checks across three boxes. This construction assumes calibrated lights and a steady surface. No evaluation view or light was screened.

#### 5.5.5 Which measurement marks release?

[Germer et al. (2026), Figs. 5–6](https://doi.org/10.1016/j.soilad.2026.100127) recorded pressure and vertical displacement below the wheel path. The two channels could take different times to settle after a pass. A return to baseline pressure at depth cannot by itself timestamp separation at the surface. Residual movement below the surface also cannot supply the visible track profile.

[Poteko, Volk and Noack (2023), pp. 12–19](https://doi.org/10.15150/lt.2023.3285) measured the depression relative to a bar across the wheel path. Their second campaign also compared distances measured inside and beside the path by sensors behind the tractor. A drone surveyed relief after the runs. A high-to-low range over an area can include a raised rim or nearby clods. A bar, two moving sensors and an aerial height range can therefore respond differently to the same pass.

For a real comparison, keep separate clocks for direct contact, local pressure recovery and the later profile. Record synchronized clearance at the patch and load evidence, then measure displacement relative to a registered pre-pass surface and an untraversed control. Keep displaced rims in the survey. Neither study supplies all these observations for our [release test](contact/Evidence.md). We [specified a check](contact/Track.md) of what a constant offset could reconcile in the published surface summaries.

[Raper et al. (1995), Fig. 1 and Eq. 1](https://www.ars.usda.gov/ARSUserFiles/60100500/csr/ResearchPubs/raper/raper_95c.pdf) sampled pressure at seven locations on a rolling tire at roughly two-degree intervals. They inferred contact length from the loaded arc and measured the rut profile after the run. A sensor attached to a lug moves relative to the ground. To recover release at a particular soil patch would also require its location relative to that patch over time.

The [track depth audit](contact/Depths.md) found that the method closest to the manual measurements on individual settings differed from the method closest on changes between settings. Even after allowing for printed precision, the best constant offset left at least 10.5 mm worst discrepancy for each method. These are descriptive comparisons of published summaries.

[Takehana, Ares and colleagues (2025)](https://doi.org/10.3390/aerospace12010071) made tracks with a loaded wheel and scanned on a subsequent pass with the wheel raised. This separates wheel motion from the scan but makes the time since contact depend on both traversals. The [timing and filter calculation](contact/WheelScan.md) also illustrates how a small difference between nominal advance and fitted spacing can put corresponding marks almost a quarter cycle apart after ten repeats. A reported smoothing window in samples needs a spatial calibration before it can support claims about slope.

#### 5.5.6 Does the sensor remember the contact?

A pressure image can supply an area measurement distinct from the applied force. [Castillo Aguilar and colleagues](https://doi.org/10.3390/s17040707) counted filtered pixels exceeding the brightest unloaded reference and weighted them by local pixel area (§4.1). At fixed 1,000 N vertical load the footprint varied with tire inflation and camber. But in one unloading test the optical interface took about 13 seconds to return to its baseline grey level (Fig. 10). A slow signal alone cannot establish slow terrain recovery.

The [OPARA truck tire records](https://doi.org/10.25532/OPARA-1028) describe a different, capacitive instrument on a flat rig. Neither the optical delay nor a detection threshold can be assigned to it from the reported pressure range. Before estimating active area we need valid cell areas, zero and missing codes, calibration limits and repeated load identifiers. Static maps alone cannot locate release in time.

Our [two-stage test](contact/Memory.md) separates a known release, a physical response and an instrument response. It asks which loss decisions remain ambiguous after a time skip and which an independent calibration could resolve.

In the [synthetic comparison](contact/Recovery.md), 12 of 16 cases shared an exact record with another case that lost its physical effect at a different time. Six also disagreed on whether the effect remained at second 6. An independent one-sample instrument calibration resolved every pair on this grid. Erasing only instrument history flipped eight readout decisions without changing any physical state.

### 5.6 Can different survey dates test transfer to new sites?

[Epple et al. (2026), §§2–5](https://doi.org/10.5194/essd-18-1275-2026) describe a promising reference for physical change under rain. Cameras repeatedly observed plots with ground control, and the processed surveys include point precision estimates and changes relative to an initial scan. Later observations share that reference. The second run after a break also inherits the earlier surface state.

We [counted possible date splits](surveys/README.md) using the journal's [Table 2](https://essd.copernicus.org/articles/18/1275/2026/essd-18-1275-2026-t02.xlsx). Its 27 dates have 11 distinct printed coordinate pairs. Of 80,730 possible selections of five dates, only 34 keep every coordinate entirely on one side. This calculation describes a hypothetical split of table entries. It does not show which plots physically overlap.

The table lists 21 dates in 2020 while §2.3 describes 13 simulations that year. We need a mapping from dates to runs before assigning groups. In 2021 three listed locations share one monitored slope. We would keep related plots, storms and reference scans together. These data could test surface displacement after a time gap. They cannot by themselves establish an effect of contact or supply optical roughness targets. We evaluated no field outcomes.

### 5.7 Directional measurements of snow and drying surfaces

The [snow measurement design](snow-angle/README.md) tests whether a restricted reflection model can reproduce directional ordering before fitting its parameters. This concerns laboratory reflectance factors. No mapping from a measurement to a unique normal or roughness is assumed.

#### Which assumptions matter for snow?

A [separate check on measured snow](snow-angle/Results.md) asks which angular responses a flat material can represent. At 700 nm, all nine complete sweeps admitted a nondecreasing response within 1% of each reading. A constant response required more than 3% in every sweep. Three sweeps were incomplete. This tests a necessary condition for the specified specular model. It does not establish that a single choice of roughness fits the data.

[Higher-order tests](angular-shape/Results.md) also constrain how quickly a flat GGX response can rise. No individual inequality excluded the specified family within 1% in any complete red sweep. In the 1500 nm infrared diagnostic, first differences excluded it at 5% in one of six complete sweeps and third differences in all six. The infrared result does not imply a visible discrepancy. Even if every inequality passes separately, the required changes to a given reading can conflict.

[Requiring consistent corrections](joint-shape/Results.md) raised the minimum error in six of the 30 complete sweeps. No decision changed at 1%, 2% or 5%. Each complete red sweep admitted one corrected sequence satisfying all grid inequalities within 1% of each reading. The corrections can differ across viewing zeniths.

[Comparing viewing zeniths](cross-view/Results.md) at the nominal ray directions ruled out a shared flat GGX mixture with separable Smith masking, Schlick Fresnel and constant diffuse reflection for all three specimens at 700 nm. With the light at 30° zenith, the response at 45° viewing zenith and 0° relative azimuth cannot exceed the response at 70° and 60° respectively under this model. The measured ratios ranged from 1.137 to 1.157. Even allowing both readings to change, at least one needs a relative correction exceeding 6.4% in each specimen. This retrospective test of printed measurements cannot distinguish changes in the sampled area, measurement effects or departures from the assumed reflection law.

[Allowing a finite detector aperture](receiver/Results.md) weakened that inference. With any normalized nonnegative weighting allowed inside each 2.05° cone, the same pair still excludes this family at 1% for all three specimens. At 5% all three ratios become compatible under extreme weighting near the rim. This is a sensitivity to the measurement model. The actual detector weights are unknown.

[Requiring equal weights at opposite offsets](aperture-balance/Results.md) restores the 5% exclusion in all three specimens. It holds even when up to one tenth of each view's weight can remain unmatched. At a limit of one quarter, two exclusions remain and the third is unresolved. These cases use the same observations. The conclusion depends on how a detector averages directions.

[Constraining only the mean direction](centroid/Results.md) separates pointing from symmetry. For instance, three rays can have their tangent offsets sum to zero even when none has an opposite partner. The table counts specimens at 700 nm for the same two views, a 2.05° half-angle and a 5% tolerance on each reading. An admitted pair does not establish a fit to the full dataset.

| Receiver assumption | Excluded | Unresolved | Pair admitted |
|---|---:|---:|---:|
| Equal opposite weights | 3 | 0 | 0 |
| Up to 10% unmatched weight | 3 | 0 | 0 |
| Mean ray on axis | 3 | 0 | 0 |
| Mean offset up to 10% of tangent radius | 2 | 1 | 0 |
| Unrestricted weights | 0 | 0 | 3 |

The two 10% limits constrain different properties. If 90% of the weight is symmetric, the remainder can shift the mean by at most 10% of the tangent radius. A small mean shift alone puts no corresponding limit on unmatched weight. Under the mean constraint alone the error interval for S3 spans 4.99% to 6.43%. These bounds leave the comparison open. No calibration of the actual instrument follows from this test.

[Adding height-correlated Smith masking](receiver/Smith.md) as an option leaves the largest possible A/B ratio unchanged. Every ray in B views the flat surface at a more grazing angle than every ray in A. For each specular lobe the change in masking therefore increases brightness by at least as large a factor in B. This preserves the exclusions for these two views, even after averaging over the detector. It does not establish which reflection law best represents the specimens.

#### Changes during a scan

Columbia's time-varying BRDF collection offers a complementary test of reflectance. The [sample list](https://www1.cs.columbia.edu/CAVE/databases/tvbrdf/download.php) describes drying clay and cement, each with 30 scans spaced five minutes apart. The [instrument](https://www1.cs.columbia.edu/CAVE/databases/tvbrdf/doc.php) uses four cameras and three successive light sweeps totalling 36 seconds. A scan occupies 12% of that nominal interval. We cannot assume constant moisture during a scan.

The [measurement format](https://www1.cs.columbia.edu/CAVE/databases/tvbrdf/format.php) describes radiance averaged over a patch. This removes the spatial signal required to verify attached detail. A narrower question remains. Can a time-dependent material predict a direction excluded from fitting? Use clay to develop the procedure and reserve cement as a separate replication with refitting. Neither would count as an independent repetition on the same material.

Before looking at sample radiance, verify timestamps, directional coverage and the camera-specific calibration from the separate reflectance standard. Reserve one entire camera across all times. Exclude published sample fits that may have used its measurements. Compare with a time-independent fit and a model that changes diffuse colour alone. Check whether a change in highlight width is distinguishable from a change in amplitude under the recorded directions. If the directions are coplanar, the reflection ambiguity in §5.3 can survive a camera holdout. Without a bound on within-scan drift, report predictive discrepancies only.

The [clay metadata check](drying/README.md#clay-metadata) failed the [fixed geometry requirements](drying/Plan.md). Across 30 scans, intervals were 300 or 301 seconds. The 120 scan and camera files had 330 to 333 light rows apiece. We counted 52 distinct light directions with nonpositive z under the proposed convention. The light schedule varied across scans. We stopped before calibration or fitting. These findings indicate a mismatch with our measurement design. They do not establish an error in the archive. The [research-use terms](https://www1.cs.columbia.edu/CAVE/databases/tvbrdf/download.php) restrict redistribution and commercial use. No sample measurements enter this release.

[Sun et al., §3.1 and Fig. 5](https://www.cs.columbia.edu/~belhumeur/journal/tbrdf-tvcg07.pdf#page=5) describe a light sweep in one plane. One camera lies in that plane and three lie outside it. The plate tilts 12 degrees to move the highlight away from an occlusion. Camera timestamps locate the moving source during acquisition. This geometry cautions against equating the laboratory vertical with the surface normal or aligning different sweeps by row number. It does not identify which archived rays to discard. The [validation in §7](https://www.cs.columbia.edu/~belhumeur/journal/tbrdf-tvcg07.pdf#page=11) provides no bound on the clay sample’s change during the three exposures. We therefore retain the rejection.

We [tested the design with invented directions](drying/README.md). We varied the angles available to a held camera and checked the local sensitivity of an analytic reflection model to diffuse brightness, highlight amplitude, width and two tilt components. A planar arrangement resolved width but missed a change in the sign of transverse tilt. A circular arrangement at constant elevation around a downward-looking camera exposed that reversal while making width indistinguishable from changes in amplitude. In both cases a camera was withheld. The directions available to that camera determined which errors the test could expose.

The [proposed allocation](drying/Plan.md) separates prediction of the same state from a new direction and prediction of a later state with no intervening observations. Only the latter removes all cameras from the forecast interval. A camera holdout alone still lets a model observe the surface at the target time.

#### 5.7.1 How much signal remains after brightness compensation?

The [noise sensitivity check](sensitivity/README.md) used five synthetic lighting layouts, three highlight exponents and two noise levels. We divided each signed response difference by its assumed noise standard deviation and removed changes explainable by diffuse and highlight amplitude. We measured the weakest remaining response to a unit contrast, scaling log exponent by 0.1 and each tilt coordinate by 0.01.

Of 30 cases, 18 lost at least one shape direction. Seven of the twelve full-rank cases had a weakest signal below one noise unit. At exponent 16 with all twelve lights and single-reading noise of 0.010, allowing brightness to vary reduced the minimum from 1.247 to 0.669. A finite contrast along each full-rank weakest direction preserved the local threshold decision. The threshold illustrates instrument sensitivity and does not establish detectability in photographs or by players.

#### 5.7.2 Does the forecast benefit survive shading?

We applied the [fixed lighting calculation](sensitivity/Lighting.md) to the 512 training nights from §4.6.5. We compared the signed action interaction after shading at the same sites. Adding the four-bit arrival reading to weather and order reduced mean absolute interaction error by 31.3–34.4% across three materials, two lighting groups and two replay steps. Endpoint errors also fell in every comparison.

The table had lower endpoint error than the network throughout. Given exact states, it also had lower interaction error. With predicted states, the network had slightly lower interaction error under the four lights outside the viewing plane, by 0.0000023–0.0000123. The table retained lower interaction error under the eight lights in the plane. The two groups also differ in elevation and size. This small reversal is specific to the synthetic response metric. No independent photographs or perceptual judgments entered the comparison.

A [post hoc omission test](sensitivity/Lighting.md#does-one-light-change-the-ranking) showed how fragile that reversal was. With predicted states, removing the light at 18° from the surface normal and 90° azimuth reversed all four apparent neural wins outside the plane. In each of the eight forecast comparisons, omitting at least one of the four surface phases also reversed the ranking. The phases contain different sets of nights. With exact states the table retained its advantage under every single omission. This evidence supports keeping the table as a control and leaves a neural advantage unestablished.

#### 5.7.3 How much does preserving site identity matter?

We [fixed a test of reference identification errors](sensitivity/Identification.md) using the original 512 training nights. It permits exchanges between mutually closest probes. A single mapping applies to both forecasts and every action, lamp and night on a surface phase. The question is whether the apparent benefit of observing arrival frost and the smaller difference between materials withstand the same class of errors. The original IDs are known.

Across the [80 eligible pairs](sensitivity/Sites.md), the forecast with an extra four-bit frost reading retained its advantage in all twelve comparisons under every permitted exchange. All eight material rankings with forecast states could reverse. A single pair exchange on one pattern, repeated over its 128 nights, could erase a strict preference in three of those eight comparisons. The experiment perturbs known labels and estimates no real error rate.

### 5.8 Which frame should stay still?

A [synthetic turntable control](motion/README.md) illustrates why we need both registered drift and error against a reference. Over twenty 18° steps, 1,008 pairs of observations passed our geometry checks. Copying the camera-space normal from the first view to the second gave zero brightness change at tracked sites but 17.27° of mean drift in object coordinates. Removing detail gave zero object drift with 5.55° of mean endpoint error.

Even with a correct point identifier, a [mirrored tangent frame](motion/Frame.md) can reverse the ranking of two predictions in a constructed comparison. Resolve the frame from geometry before subtracting normals. If only a range of rotations is known, apply the same uncertainty to both methods. In one example the two loss intervals overlap, yet the first method has smaller error under every shared transform.

The [DiLiGenT-MV documentation](https://sites.google.com/site/photometricstereodata/mv) lists meshes, calibrated views and directional lighting. [Cao et al., §4](https://openaccess.thecvf.com/content/CVPR2024/papers/Cao_SuperNormal_Neural_Surface_Reconstruction_via_Multi-View_Normal_Integration_CVPR_2024_paper.pdf#page=5) describe a rotating object. A static multiview comparison would require transporting normals and light directions into a common object frame. It could test geometric correspondence across viewpoints. We have inspected no benchmark samples, and static poses cannot establish stability during continuous motion or a weather change.

[Oxholm and Nishino’s multiview collection](https://vision.ist.i.kyoto-u.ac.jp/codeanddata/multinatgeom/) documents a change of finish on the Pig object between lighting environments. It offers no matched pair isolating that treatment. A [separate angular example](acquisition/Angular.md) shows a second limitation. A coarse illumination probe can miss a changing component even when the camera samples every viewing direction. Two explanations agree on every reading but predict changes of +1/256 and −1/256 under one common light. Independent evidence that the light stayed fixed resolves the sign in this example. These are constructed values.

A [constructed reference-patch test](acquisition/Phase.md) illustrates how angular alignment enters the comparison. We divided the target’s fourth harmonic by that of an unchanged reference under the same light. One unknown angle shared between visits forces an increase for the two example readings. Letting the angle change by 0.025° permits both signs. The threshold depends on the chosen signals and uncertainty disks. We have no corresponding bound for an actual camera.

[Allowing error in the reference reading](acquisition/RawReference.md) changes the decision even with fixed alignment. On the same constructed centers, independent reference errors up to 0.05% preserve the increase. At 0.1% both signs and a tie are possible. The error limits apply to the complex harmonic coefficient, with the target uncertainty held fixed. They describe this example alone.

#### 5.8.1 What does a measured roughness label establish?

[Guo et al., §§3.1–3.2 and Figs. 1–4](https://photometricstereo.github.io/imgs/diligentrt/CameraPaper.pdf#page=4) describe [DiLiGenRT](https://photometricstereo.github.io/diligentrt.html). Nine mold finishes crossed with six silicone formulations give 54 specimens of the same nominal shape. Each has 100 light directions. The authors measure local height using interferometry and report Sa, the average absolute height deviation from the local mean. They measure transmission separately on thin disks. Neither measurement directly gives a registered map of the exponent or roughness in our shader.

The [supplement, §§A–B](https://photometricstereo.github.io/imgs/diligentrt/CameraSupp.pdf#page=1) describes direction calibration with six mirror spheres, a fixed view and ten exposures from 1 to 10 ms at each light position. It assumes approximately uniform illumination. The reference sphere supports a geometric normal check across material conditions. A method that simply returns the sphere normal can match that target while erasing all local detail. The same mold finish at two translucencies also gives no assurance of correspondence between individual microscopic features.

For a future static test, separate shape accuracy from prediction of images under excluded lights. Include a sphere-only control. Reserve every exposure of an excluded light. Keep all captures of a specimen together and distinguish a new finish from a new formulation. Hold out entire mold or formulation groups for the respective claim. A single specimen per combination cannot estimate manufacturing variability within that combination. This is a methods audit. No sample images, released evaluation scores or fitted maps were used.

[Han et al. (2007)](https://www.cs.columbia.edu/~bosun/sig07.htm) describe filtering the normal distribution for nonlinear shading. A separate question is whether the resulting images retain enough spatial information to test attachment. We [specified a controlled comparison](acquisition/Spatial.md) that averages intensities after shading and varies the footprint independently of lighting.

#### 5.8.2 A spatial blind spot

A [controlled row swap](acquisition/Footprint.md) changed the signed neural history drift by .001882 RMS at native sampling. Both square footprints (2 × 2 and 3 × 3) missed it under all four lamps on the repeated tile. A 3 × 2 probe detected it under every lamp. All footprints detected the same swap on a nonrepeated grid. This motivates a separate [noise amplification check](acquisition/Inverse.md) before interpreting scalar full rank.

#### 5.8.3 Full rank still amplifies noise

For the [four measured footprints](acquisition/Noise.md) at every cyclic origin on a 12 × 12 grid, exact local reconstruction multiplied the standard deviation of independent measurement noise by 13. Least squares reduced that factor to 3.28. Its worst Euclidean gain was 9. Both recovered noiseless scalar images. These gains require separate measurements. Refiltering a single blurred frame cannot recover a missing mode.

### 5.9 Does dry soil return to the same appearance?

[McGuirk, Cairns and Evans (2024), Figs. 3–5](https://doi.org/10.1177/27551857241266855) report higher dry reflectance in the second measurement round than in the first for all nine soil samples. Both rounds began at nominally zero moisture. The average change from the second to the third round was statistically unresolved. The samples underwent mixing, wetting to saturation and oven drying. These observations challenge a model that maps soil identity and current moisture alone to a unique spectrum under that protocol. They do not isolate rainfall, establish a monotonic response to repeated cycles or track the same surface grains.

[Jacquemoud, Baret and Hanocq (1992), pp. 126–127](https://www.ipgp.fr/~jacquemoud/publications/jacquemoud1992a.pdf#page=4) measured directional reflectance at several moisture levels and surface preparations, with roughness characterized from laser height profiles. A height profile and the width of a specular lobe describe different quantities. Neither the profile nor a contact-probe spectrum supplies a target map of shading normals and roughness for our renderer.

For a future soil comparison, keep a handled control alongside each wetting treatment. Match final moisture and measure changes in height, diffuse brightness and directional response separately. Hold out entire trays for transfer and lighting directions for relighting. Compare the moisture-only model first with a physical model that retains surface changes. Then give both shading methods the same state and geometry. If diffuse brightness alone explains the held-out response, the experiment offers no evidence for a learned roughness correction. Where grains move, require verified correspondence or limit the claim to patch averages. We reviewed the published methods and findings only.

Two public archives suggest a narrower test of drying at a fixed lighting configuration. [Philpot (2026)](https://doi.org/10.1016/j.rse.2026.115312) reports four soils measured at 15-minute intervals. The [version 2 catalogue](https://data.mendeley.com/datasets/s8bnnvhnvp/2) lists reflectance spectra and metadata including sample mass and viewing and lighting angles. [Nolet et al. (2014), Methods and Fig. 4](https://doi.org/10.1371/journal.pone.0112151) recorded beach sand reflectance every five minutes during drying, with a nadir view and a lamp 30° from vertical. The reported drying sequences do not by themselves provide paired wetting and drying observations at matched final moisture. They could inform a time course of reflectance. They cannot establish a weather-order effect, recover a specular lobe from one direction or verify that a normal stayed attached to a particular grain. We inspected publication and catalogue descriptions only.

#### 5.9.1 Can equal bulk water hide a different surface?

A separate experiment did observe both paths. [Tian and Philpot (2015)](https://doi.org/10.1117/12.2188478) first misted quartz sand from above, then drew water in from below to reach saturation and let it evaporate. They weighed the sample and measured its spectrum from overhead with a lamp 35° from vertical. Their [methods and Fig. 3](https://www.researchgate.net/profile/William-Philpot/publication/286182581_Spectral_reflectance_of_drying_soil/links/5671652b08ae5252e6f3f068/Spectral-reflectance-of-drying-soil.pdf#page=5) show higher reflectance during drying than wetting at comparable bulk water contents, particularly at 1700 nm. Their proposed explanation concerns where water sits within the sand. The measurement does not resolve the water profile directly.

A 0.01 g water difference in the reported 24.5 cm³ holder corresponds to about 0.00041 in volumetric water fraction, assuming 1 g/cm³ for water. This converts the stated balance precision to a fraction. It neither bounds the uncertainty of a matched comparison nor measures water in the optically sampled layer. The infrared result alone does not specify an RGB response.

For a future test, record near-surface water independently of the target spectrum and measure bulk water by mass. Match on bulk water within the common range of the two paths using a tolerance fixed from repeat measurements. Keep entire trays out of fitting. Compare predictions using bulk water alone, bulk plus near-surface water, and both measurements plus the history of water delivery. Report the signed drying-minus-wetting reflectance difference and its prediction error separately from endpoint error. If the second predictor recovers the contrast and history adds no benefit on held-out trays, the apparent need for history may come from measuring the wrong layer. A forecast must still predict that layer without access to the future reading.

This is a proposed state sufficiency test. The published experiment changed the water delivery method, used a single viewing and lighting geometry and did not reverse an identical sequence of weather events. It supplies evidence for path dependence of patch reflectance at matched bulk moisture, leaving registered shading detail and the effect of weather order unresolved.

#### 5.9.2 Does a moisture series identify both paths?

[Hick et al. (2026), methods and Fig. A2](https://doi.org/10.1111/ejss.70319) describe a dry scan, water addition to a high moisture level, equilibration, and then scans during staged drying. They repeated the procedure with extra water for some soils. Three contact-probe readings at different locations were averaged for each moisture level. This design supports a comparison of moisture response across soils. The procedure alone does not establish an ascending sequence at the same intermediate levels as the descending sequence.

We checked the documentation and column names in the [versioned release](https://doi.org/10.5281/zenodo.19462976). The [spectral table](https://github.com/DeniseHck/soil-moisture-reflectance-spectroscopy/blob/v.1.3/Data/sample_spectra.csv#L1) identifies sample, moisture, wavelength and reflectance. The [attributes](https://github.com/DeniseHck/soil-moisture-reflectance-spectroscopy/blob/v.1.3/Data/samples_attributes.csv#L1) and [sample lookup](https://github.com/DeniseHck/soil-moisture-reflectance-spectroscopy/blob/v.1.3/Data/samples_LUCASID_lookuptable.csv#L1) add soil properties and location identifiers. Those headers do not establish branch, cycle, observation time or an independent near-surface water reading. Sorting moisture levels cannot recover that information. We therefore exclude these tables from the paired path test. We did not inspect measurement rows or score a model.

#### 5.9.3 Can a moisture reading determine the ratios between bands?

We tested a narrower question on the [Karlsruhe data](soil-colour/Results.md). [Riese and Keller](https://doi.org/10.5281/zenodo.1227836) report a moisture reading at 2 cm depth and a mean spectrum for each observation of one soil sample. For each exact moisture reading we allowed an independent shape across the 470, 550 and 650 nm bands. An observation could scale its entire shape by any positive factor. The [plan](soil-colour/Plan.md) fixed the three bands and relative error tests before we inspected measurement rows.

Only 300 of 679 observations shared their reported moisture value with another record. At 5% tolerance, two groups containing six observations could not be represented this way. The minimum tolerance for all groups was above 8.5308% and at most 8.5309%. Records 414 and 641 alone require this much freedom. The allowed intervals for their 470-to-650 nm ratios cannot overlap at a smaller tolerance than this bound.

![For two records with equal probe readings, the ratios compatible with five percent band error do not overlap.](soil-colour/intervals.svg)

Adding temperature reduced the required tolerance to below 0.4%, but only ten observations still belonged to repeated groups. We [checked this change retrospectively](repeat-support/Results.md) by counting all ways to form five disjoint pairs with equal reported moisture within each pair. Of 5,037,208,102 partitions, 28,280,667 (0.5614%) matched or improved on the observed maximum error. At the original 5% tolerance, 93.6483% passed.

Fixing the number of pairs at each moisture reading left only three partitions. Four pairs were fixed, including the one that set the largest error. Every choice for the remaining pair had smaller error. All three partitions therefore tied. These are counts of ways to group the same records. They cannot establish predictive benefit or isolate temperature from the timing of observations. There is no controlled reversal of weather order, independent surface moisture measurement or site-level shading reference.

## 6. Reproduction and limitations

The [public reproduction](README.md) rebuilds the models from [synthetic inputs](DATA.md) and compares outcomes to frozen reports. The same weather pairs have been used in successive exploratory comparisons. The material target is analytic and deliberately simple. The lookup model exploits prior knowledge of that family. The full rendering study is prospective. No blinded preference, natural weather forecast, GPU timing or engine performance result is reported here.
