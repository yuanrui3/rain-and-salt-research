# Rain & Salt Research

**How much of yesterday’s weather does a surface need to remember?**

Take two windshields through the same rain and cold. Reverse the order of those events. After six minutes of identical weather and three minutes of automatic defrost, how much frost should remain?

![Two simulated histories with the same final weather. The fine replay gives 0.967 frost intensity for rain first and 0.000 for cold first. A model without event order predicts 0.286 for both.](weather-order.svg)

This is the first evaluation pair, number 512, from the [synthetic windshield data](DATA.md). It illustrates what can go wrong when a predictor loses event order. All aggregate results below include both branches of every eligible pair.

[Pond research brief and fit comparison](article/PondBrief.md) · [Five questions and results](article/Evidence.md) · [Working paper](PAPER.md) · [Supporting analyses](Appendices.md) · [Supplementary evidence](SUPPLEMENT.md) · [Prior work and scope](scope/README.md) · [Paper revision history](https://github.com/yuanrui3/rain-and-salt-research/commits/main/PAPER.md) · [Data and provenance](DATA.md) · [Study protocol](PROTOCOL.md) · [File checksums](SHA256SUMS)

**[Short paper · When a steadier ice prediction yields less stable shading](article/ShortPaper.md)** follows the effect of weather order from a pond simulation to roughness and surface normals. It includes the failed comparison with the physical solver and the sensitivity to training folds.

[What should a pond remember when you leave?](normal-geometry/RestartGuide.md) follows two identical-looking saves through two hours of cooling and explains when two bytes are enough. In the [three-forecast study](forecast-branch/README.md), saving before the weather is known doubles the smallest worst-case error from one mismatched observation to two out of 721.

[Independent offline evaluation for openpilot](vision-replay/FieldGuide.md) · [Try the camera inventory with synthetic inputs](vision-replay/Inventory.md)

## What we found

**One bit for weather order helped more than finer frost bins.** In a [five-bit comparison](forecast/README.md), saving which event happened first reduced error in the predicted response to idling with defrost by 61.8% relative to uniform bins. Adaptive bins reduced it by 3.9%. We excluded each night from its own fit within the 512 simulated training pairs.

![Five-bit codes on simulated training nights. Adaptive thresholds merged many fewer pairs than uniform bins, yet action errors were close. Saving the order reduced error to 0.1156.](forecast/forecast.svg)

The [decision table](SUPPLEMENT.md#411-which-decisions-does-the-evidence-support) separates what the synthetic tests resolve from questions that need real observations or performance measurements.

- **Steadier thickness did not guarantee steadier shading.** We [cross-fitted six corrections](penalties/README.md) on 164 previously inspected pairs from 512 synthetic pond training pairs. Increasing the weight on the interaction between weather order and update timing reduced thickness drift by 7.9%. With the fitted neural material and eight-bit frost, roughness drift rose by 16.5% and normal drift rose by 18.1%. Every method received the same reference coverage for each branch. The uncorrected solver estimated the thickness response more accurately than all six fits.
- **The material curve could reverse the ranking.** We kept the same predictions and masks for all 164 pairs. [Moving one bend](spill/HingeResults.md) in an increasing roughness curve changed which fit gave less drift. A narrow smoothing of both bends preserved that reversal. The size of these effects in rendered images is unknown.
- **Removing a storm from training changed the result.** With fits fixed, the eight-bit drift directions survived all 164 single-pair omissions. [Refitting without each omitted pair](deletion/Results.md) reversed at least one eight-bit shading comparison in 38 of 164 cases. With continuous frost, removing pair 30 from scoring alone reversed both material comparisons. These tests reuse storms and cannot estimate failure rates on new weather.
- **The same memory rule gave opposite results with two shaders.** In a [synthetic stamp test](contact/TransferResults.md), averaging two possible histories reduced worst-case normal error with the exact material and increased it with the network at all 13 primary probe positions. Only four distinct sets of histories were represented. The largest network increase was 9.01 × 10⁻⁷ RMS. Visibility was not tested.
- **The measurement area changed which material won.** Comparing point predictions with a reference averaged over a 5 mm square favoured the network in all four synthetic contact comparisons. [Matching the averaging area](area-average/Results.md) favoured the table in all four.
- **The rounding rule mattered.** Moving only the [shared threshold for frost](offset-sweep/Results.md) reversed the comparison for frost input, roughness and shading normals together over 34.53% of the offset range.
- **Registration affected which material won.** At eight seconds in a [synthetic contact test](shift/Results.md), both materials beat omission under every shared shift up to 2.5 mm per axis. The fitted table [won on both channels at both active times](shared-shift/Results.md) at exact alignment. That lead persisted across about 0.005% of the shift square.
- **A material can preserve a state error.** The streaming predictor retained substantial frost in [11 of 181 clear histories](coupled/melt.txt), even though the material itself clears perfectly when given zero.
- **A simple physical control was hard to beat.** In [128 development pairs](transition/README.md), a learned correction reduced rime error but increased errors in heat and the effect of swapping two weather events.
- **Prior readings helped when the wind blew.** In [96 new synthetic storms](development/README.md), three observations reduced a physical estimator’s thickness error by 67.37% relative to one. In calm air the estimates tied. Both roughness intervals crossed the cost allowance on training storms and fell below it on development storms.
- **Weather changed the response to defrost.** In [512 training nights](interaction/README.md), reversing rain and cold changed the effect of idling with defrost. The direction varied across nights. On the same synthetic plane, coarsening the physical replay changed the material errors more than switching between the network and the fitted table.
- **The material ranking depended on the test.** With reference states, a [fitted table](lookup/README.md) beat the network on four windshield measures, including endpoint normal angle. Given the same [grid of frost inputs](penalties/Choice.md), the network better reproduced changes in normal vectors and the table better reproduced roughness changes. The grid and the windshield histories use different inputs and metrics.

These are exploratory results on synthetic data. They do not establish improved photorealism, real-time performance, or the accuracy of natural ice forecasts.

## How to read a return visit

At 60 minutes, [two simulated ponds](article/ReturnVisit.md) already differed in their coverage bytes. Their registered normals and roughness still matched. Ten minutes later both material channels differed. Distinguishing a state change from a shading change matters in two other tests.

* **Which frost level is the target?** In the [windshield study](availability/FullCross.md), the lookup table came closer to analytic shading at the supplied frost levels in all 24 forecast comparisons. When we scored the same predictions against replay instead, the network won in 16 of those same comparisons by [offsetting forecast errors](availability/CrossOffset.md). The comparisons reuse 512 synthetic nights.
* **Which run supplied the measurement?** In [invented records](observability/ContactJoin.md), eight of eleven deliberately introduced faults passed separate physical and view checks. Matching the records to each other caught all eight. The [isolated contact pilot](contact/PilotResults.md) used nonpublic logs and produced no images.

With all 16 pattern and grid combinations, all twelve rankings including replay controls survived [switching the reference step for every night](availability/CrossReference.md). One could reverse if the reference step varied selectively by night. These are tests of measurement choices on simulated data.

## Reproduce on a CPU

To check the [worst-case drift comparisons](penalties/Archive.md) using only the Python standard library, run `python -B penalties/archive.py` from the repository root. Compare the output with [these nine rows](penalties/archive.txt). This checks the arithmetic from stored scores. The full run below also verifies those scores against the fitted models.

Use Python 3.12 with NumPy. The scripts need no game engine, GPU, remote service or additional datasets. Run from the repository root with assertions enabled.

```sh
git clone https://github.com/yuanrui3/rain-and-salt-research.git
cd rain-and-salt-research
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python reproduce.py
```

The [runner](reproduce.py) verifies the manifest, refits both models in a temporary directory, checks the resulting arrays, and compares experiment outputs to the reference reports. It leaves the checkout unchanged. A successful run ends with `All CPU checks passed.` For a quick file integrity check, run `python reproduce.py --verify-only`.

The [data notes](DATA.md#generated-tasks) distinguish public replays from checks of published summaries. The isolated contact pilot and its sparse sampling analysis use nonpublic logs. The runner tests the sampling rules on invented traces and checks the paper against the pilot summary. It cannot regenerate the pilot measurements.

The [article checks](article/check.py) compare numerical claims with the released records, including the weather and action contrasts, frost rounding, lighting and registration bounds. The [fault tests](article/test_check.py) change one claim or input record at a time and require a rejection for the expected reason. Separate tests check the [snow comparisons](centroid/test_claims.py), [recovery tables](site-link/test_tables.py) and [shift figure](shift/test_report.py). These tests protect the reported numbers. Scientific interpretation requires separate review.

[What the interaction misses](article/Action.md) uses the two weather orders to measure how much shared error disappears in subtraction. The [reproduction](article/test_action.py) compares the calculation from published means with direct paired predictions.

## Experiments

| Question | Method and evidence | Run one experiment |
|---|---|---|
| What disappears if we discard event order? | [Paired weather histories](DATA.md) · [scores](metrics.txt) | `python fit.py pairs.jsonl` |
| What changes with the integration step? | [Numerical sensitivity](numerics.txt) | `python refine.py pairs.jsonl finer.jsonl` |
| Can a compact memory survive different time steps? | [Exponential memory and a shared learned readout](dynamics/README.md) | `python dynamics/stream.py` |
| Do the two training penalties overlap? | [Exact loss decomposition](scope/README.md) | `python scope/check.py` |
| Could the mix of early and late updates change the decision? | [Schedule weights and conditional errors](article/Schedules.md) | `python article/schedule.py` |
| Can eight error summaries still miss drift? | [Sharp bounds and a matched example](scope/Margins.md) | `python scope/test_margins.py` |
| Which drift rankings survive reduced reporting? | [Archive audit](scope/ArchiveResults.md) | `python scope/reduced.py` |
| Does stabilizing thickness also stabilize shading? | [Six matched losses](penalties/README.md) | `python penalties/study.py` |
| Where does an ice change disappear? | [Update order, coverage and frost precision](visibility/Results.md) | `python visibility/measure.py` |
| What if the two histories update at different times? | [A reversal with fixed checkpoint frequencies](schedule-pairs/Results.md) | `python schedule-pairs/score.py` |
| Did rounding explain the drift increase? | [Continuous and eight-bit frost](penalties/Precision.md) | `python penalties/packing.py` |
| Does the normal comparison depend on the frame? | [Transport bounds](normal-geometry/README.md) and [fitted results](normal-geometry/Results.md) | `python normal-geometry/score.py` |
| How does clamping a directional lamp affect a signed change? | [Hemisphere integral](normal-geometry/Hemisphere.md) and [fitted comparison plan](normal-geometry/LampPlan.md) | `python normal-geometry/test_hemisphere.py` |
| Can normal errors cancel and still leave a lighting error? | [Exact condition and cubic example](normal-geometry/Horizon.md) · [Compression reversal](normal-geometry/HorizonResults.md) · [Upward axes](normal-geometry/TiltResults.md) · [Pooled criterion](normal-geometry/Pooled.md) · [Integer bounds](normal-geometry/IntegerResults.md) | `python normal-geometry/horizon_score.py` |
| Does diffuse lighting reverse the normal ranking? | [Registered results](normal-geometry/LampResults.md) and [grazing directions](normal-geometry/Grazing.md) | `python normal-geometry/lamp_score.py` |
| Can a single high lamp disagree with the mean ranking? | [Continuous disk protocol](normal-geometry/FixedLampPlan.md) | `python normal-geometry/test_fixed_disk.py` |
| Which comparisons hold across the whole lamp cap? | [Fixed-direction results](normal-geometry/FixedResults.md) | `python normal-geometry/fixed_score.py` and `python normal-geometry/fixed_audit.py` |
| What changes under a shared sky or local illumination? | [Uniformity and a counterexample](normal-geometry/Sky.md) | `python normal-geometry/test_sky.py` |
| Can a light histogram hide a reversal? | [Four-site construction](normal-geometry/Assignment.md) and [fitted comparison](normal-geometry/AssignmentResults.md) | `python normal-geometry/assign_score.py` |
| Can each site choose any high direction? | [Certified extrema](normal-geometry/LocalResults.md) and [matrix argument](normal-geometry/LocalGeometry.md) | `python normal-geometry/local_replay.py` |
| Can a time skip lose a direction when the normal returns? | [Closed paths and the orientation budget](normal-geometry/Loop.md) | `python normal-geometry/test_loop.py` |
| How do tilt and turn limits change that budget? | [A path bound and its failed first estimate](normal-geometry/Cap.md) | `python normal-geometry/test_cap.py` |
| Does this material carry a direction between visits? | [Registered material](materials/ice.py) and [readout check](normal-geometry/test_frame.py) | `python normal-geometry/test_frame.py` |
| Can a smaller frost code preserve a weather contrast? | [Endpoint test](frost-code/Results.md) and [signed response](frost-code/SignedResults.md) | `python frost-code/score.py` and `python frost-code/signed.py` |
| Does a bound on one signed response protect a drift comparison? | [Seven-bit drift comparison](frost-code/DriftResults.md) | `python frost-code/drift.py` |
| Which splits reversed twice? | [The same splits at three precisions](frost-code/Paths.md) | `python frost-code/test_paths.py` |
| Can equal state shifts change the material contrast? | [Finite grid](penalties/Equal.md) | `python penalties/grid.py` and `python penalties/verify_grid.py` |
| Can two orders of the same weather actually produce such shifts? | [Two orders of a clear night](reachable/Results.md) | `python reachable/experiment.py` |
| How much does shared motion contribute to frost drift? | [Cancellation between contributions](drift-terms/Results.md) | `python drift-terms/measure.py` |
| Can a different monotone path overturn that explanation? | [Bounds for both contributions](path-bounds/Results.md) | `python path-bounds/envelope.py` |
| Does moving the byte threshold change the comparison? | [Sensitivity to common rounding](offset-sweep/Results.md) | `python offset-sweep/measure.py` |
| Can the most stable material miss the target response? | [Fixed input contrasts](penalties/Conditional.md) | `python penalties/codes.py` |
| Does the network also beat a fitted table? | [Accuracy and stability by channel](penalties/Choice.md) | `python penalties/table.py` and `python penalties/test_table.py` |
| How many changed codes must cancel? | [Integer bounds](penalties/Cancellation.md) | `python penalties/counts.py` |
| Does threshold position affect the comparison? | [Shared rounding](penalties/Shared.md) | `python penalties/test_threshold.py` |
| Does the mean survive shading? | [Material interpolation](penalties/Interpolation.md) | `python penalties/nonlinear.py` |
| Did thickness and shading drift change together? | [Pair counts and sensitivity to omissions](penalties/Concentration.md) | `python penalties/influence.py` |
| What if we also remove the storm from training? | [Paired scores before and after refitting](deletion/Results.md) | `python deletion/refit.py` |
| Does changing training folds alone reverse a shading result? | [Same storms, different assignments](fold-choice/Results.md) | `python fold-choice/score.py` and `python fold-choice/audit.py` |
| Which splits change direction after rounding? | [Precision within each split](fold-choice/Precision.md) | `python fold-choice/test_precision.py` |
| Can both physical coordinates improve while a blend gets worse? | [Second moments of schedule drift](state-metric/Results.md) | `python state-metric/replay.py` |
| Do individual examples coincide with influential omissions? | [Three of 38 with eight-bit frost](deletion/Overlap.md) | `python deletion/link_overlap.py` and `python deletion/audit_overlap.py` |
| Where did the drift increase start? | [From rime to shaded ice](penalties/Path.md) | `python penalties/stages.py` |
| Does the result depend on knowing the ice coverage? | [Reference and predicted coverage](coverage/Results.md) | `python coverage/measure.py` |
| Does surface detail stay attached when a camera moves? | [Planar reprojection and mask checks](materials/README.md) | `python materials/check.py` |
| How much appearance error comes from state? | [Crossed comparison](coupled/README.md) | `python coupled/run.py` |
| When does predicted frost fail to clear? | [Post hoc thaw analysis](coupled/melt.txt) | `python coupled/melt.py` |
| Is learning the thermal update worthwhile? | [Free rollout versus physical solvers](transition/README.md) | `python transition/rollout.py` |
| Does the update schedule change the weather response? | [Paired subdivision test](subdivision/README.md) | `python subdivision/compare.py` |
| Does saving a preview change later ice? | [Observation timing](observations/README.md) | `python observations/study.py` |
| Does exact subdivision identify the effect of switching weather? | [Sampling and the sign of a response](observations/Aliasing.md) | `python observations/test_aliasing.py` |
| Can one reading bound the error or determine its sign? | [Two measurements and their limits](observations/Probe.md) | `python observations/test_probe.py` |
| Can prior observations identify wind exposure? | [Discrete inverse problem](shelter/README.md) | `python shelter/check.py` |
| Does the benefit survive measurement noise and intermediate sites? | [Exposure sensitivity](exposure/REPORT.md) | `python exposure/study.py --check` |
| Can a smaller search preserve both physical and material accuracy? | [Six error margins](inverse-cost/README.md) | `python inverse-cost/verify.py` |
| Does the history benefit depend on the integration step? | [Two-second reference](integration/README.md) | `python integration/replay.py` |
| What happens with new storms and sites? | [Wind exposure development comparison](development/README.md) | `python development/study.py` |
| Why was the gain smaller for weather order? | [Shared errors and paired uncertainty](development/Shared.md) | `python development/interpretation.py` |
| Does the noise model affect the inferred state? | [Clipped observations](likelihood/README.md) | `python likelihood/check_noise.py` |
| How does weather order change the effect of defrost? | [Interaction across four matched outcomes](interaction/README.md) | `python interaction/contrast.py` |
| How much action information does a frost reading lose? | [Snapshot error bounds](memory/README.md) | `python memory/bound.py` and `python memory/audit.py` |
| Can one frost code remember order across solver resolutions? | [Stability results](memory/StableResults.md) and [two-night example](memory/StableExample.md) | `python memory/test_stable.py` |
| How many codes must change to distinguish every order? | [Threshold budget results](memory/ChangesResults.md) and [example](memory/ChangesExample.md) | `python memory/test_changes.py` |
| How precise must the input to a five-bit code be? | [Threshold margin results](memory/MarginResults.md) | `python memory/test_margin_report.py` |
| Which grid alignments preserve all labels? | [Rounding results](memory/PhaseResults.md) | `python memory/test_phase_report.py` |
| Which defrost errors survive a new table? | [Arrival grid results](memory/RecoveryResults.md) | `python memory/test_recovery_report.py` |
| How much do identical fitting labels leave undecided? | [Threshold placement results](memory/SlackResults.md) | `python memory/test_slack_report.py` |
| Do equivalent fitting codes minimize the same shading errors? | [Forecast sensitivity results](memory/TransferResults.md) | `python memory/test_transfer_report.py` |
| What does uncertainty cost a smooth defrost forecast? | [Four-case results](memory/RobustResults.md) · [Triangle limit](memory/Triangle.md) · [Midpoint results](memory/ChordResults.md) | `python memory/test_robust.py` |
| How large is the worst-case penalty from requiring one frost pair? | [Numerical results](memory/RadiusResults.md) · [Protocol](memory/RadiusPlan.md) | `python memory/test_radius.py` |
| Can an order flag beat the shared-pair oracle? | [Cross-fitted protocol](memory/OrderPlan.md) | [Results](memory/OrderResults.md) |
| Does the order advantage survive neural shading? | [Material comparison](memory/MaterialOrderPlan.md) | [Results](memory/MaterialOrderResults.md) |
| Does order help every fixed normal projection? | [Directional protocol](memory/DirectionalPlan.md) | [Results](memory/DirectionalResults.md) |
| Can site-specific axes reverse the directional gain? | [Spatial protocol](memory/SitePlan.md) | [Results](memory/SiteResults.md) |
| Can cylindrical curvature reverse the gain? | [Continuous bend protocol](memory/BendPlan.md) | [Results](memory/BendResults.md) |
| Does the order advantage survive cosine clamping? | [Lamp arc protocol](memory/ArcPlan.md) | [Results](memory/ArcResults.md) |
| Can a single lamp angle reverse the average gain? | [Continuous search](memory/WorstLampPlan.md) | [Results](memory/WorstLampResults.md) |
| How well do the codes predict action responses? | [Fold-excluded forecasts](forecast/README.md) | `python forecast/study.py` and `python forecast/audit.py` |
| Does the frost reading help once order is known? | [Matched input controls](chronology/README.md) | `python chronology/study_controls.py` |
| How reliable must the order flag be? | [Paired flag errors](flag-reliability/Results.md) | `python flag-reliability/reliability.py` |
| Can sites on one surface disagree? | [Common history across a windshield](flag-reliability/Surface.md) | `python flag-reliability/surface.py` |
| Can a shading error offset a forecast error? | [Signed errors at fixed points](cancellation/README.md) · [Projected error bounds](cancellation/ProjectionResults.md) | `python cancellation/measure.py` |
| Can a changing comparison set reverse the trend? | [Fixed anchor analysis](support/README.md) | `python support/compare.py` |
| What is known about an independent melt sequence? | [Source and timing audit](flash/README.md) | `python flash/offline.py` |
| Do different survey dates imply different sites? | [Rainfall survey metadata](surveys/README.md) | `python surveys/check.py` |
| Which dune tests have paired profile names? | [Wave flume directory audit](dune/Directory.md) | `python dune/test_directory.py` |
| Can a sand update reuse one profile across the flume? | [Calibration disagreement](dune/Registration.md) and [measurement plan](dune/Plan.md) | `python dune/test_strip.py` on invented coordinates |
| Which named dune profiles are empty? | [Schema stop and amended replay](dune/Empty.md) | `python dune/test_empty.py` and `python dune/test_amended.py` |
| Does one shared change fit the three measured lines? | [Dune results](dune/Results.md) and [nested grids](dune/Nesting.md) | `python dune/test_summary.py` and `python dune/summary.py` |
| Can lost support conceal a conflict? | [Fixed-grid deletion plan](dune/SupportPlan.md) | `python dune/test_support.py` on invented profiles |
| How many lost returns hide the measured conflicts? | [Nested losses of support](dune/SupportResults.md) | `python dune/recount.py` |
| Does a held camera resolve tilt and width? | [Angular sensitivity and forecast tests](drying/README.md) | `python drying/test_screen.py` |
| Is a full-rank signal strong enough? | [Noise and unknown brightness](sensitivity/README.md) | `python sensitivity/measure.py` and `python sensitivity/audit.py` |
| Does the forecast gain reach the shaded surface? | [Defrost under twelve lights](sensitivity/Lighting.md) | `python sensitivity/transfer.py` |
| Which frame should stay still? | [Shading on a rotating object](motion/README.md) | `python motion/turn.py` and `python motion/audit.py` |
| Does a mirrored tangent frame change the winner? | [Shared rotation and handedness](motion/Frame.md) | `python motion/test_frame.py` |
| Can all views still miss the sign of a material change? | [Angular averaging and illumination](acquisition/Angular.md) | `python acquisition/test_angular.py` |
| When does a stable reference resolve the sign? | [Alignment between visits](acquisition/Phase.md) | `python acquisition/test_phase.py` |
| What if both readings have error? | [Uncertain reference](acquisition/RawReference.md) | `python acquisition/test_raw_reference.py` |
| Can a perfect interpolation identify a changing surface? | [Synthetic lighting and timing controls](highlights/README.md) | `python highlights/study.py` |
| Can an unseen light miss a reversed material response? | [Directional lighting controls](relighting/README.md) | `python relighting/study.py` |
| Can matched temporal filtering reverse the material ranking? | [Light history and display error](display/README.md) | `python display/study.py` |
| Can reversed light orders recover raw scores? | [Conditions and counterexamples](display/Reverse.md) | `python display/reverse.py` |
| Does the frost reading still help after temporal filtering? | [Balanced windshield lighting](display/Order.md) | `python display/balanced.py` |
| How much does a common light history matter? | [Site-specific illumination](display/Local.md) | `python display/mixtures.py` |
| Can choosing one direction per night reverse a ranking? | [How widely lighting is shared](display/Scope.md) | `python display/sharing.py` |
| Does a random light preserve the ranking? | [Assignment probabilities and bounds](sampling/README.md) | `python sampling/evaluate.py` |
| Does measured snow follow the ordering of a flat GGX material? | [Red and infrared comparisons](snow-angle/Results.md) | `python snow-angle/measure.py` |
| Can different views share one snow curve? | [Measured errors and storage](snow-code/Results.md) | `python snow-code/test_results.py` |
| Is the 1% rounding miss unavoidable? | [Half-precision results](snow-code/LatticeResults.md) | `python snow-code/test_lattice_report.py` |
| Can a rising response still contradict the flat shader? | [Measured angular bounds](angular-shape/Results.md) | `python angular-shape/report.py` |
| Can separate angular checks require incompatible corrections? | [Joint measurement results](joint-shape/Results.md) | `python joint-shape/measure_joint.py` |
| Can one flat material explain several viewing zeniths? | [Measured cross-view ratios](cross-view/Results.md) | `python cross-view/measure_pairs.py` |
| Would angular averaging change that conclusion? | [Finite detector sensitivity](receiver/Results.md) | `python receiver/study.py` |
| Does the masking law explain the measured ratio? | [Height-correlated Smith masking](receiver/Smith.md) | `python receiver/test_smith.py` |
| Could one common tilted normal change the snow comparison? | [Tilt sensitivity](normal-tilt/Results.md) | `python normal-tilt/report_tilt.py` |
| How much does weighting opposite rays equally matter? | [Sensitivity to angular weighting](aperture-balance/Results.md) | `python aperture-balance/measure.py` |
| Can moisture alone specify soil colour up to brightness? | [Three measured bands at matching moisture readings](soil-colour/Results.md) | `python soil-colour/report.py` |
| Does one frost blend fit three wavelengths? | [Six laboratory records and the effect of zero spread](frost-line/Results.md) | `python frost-line/test_geometry.py` |
| Can all band pairs fit separately while a shared blend fails? | [Absolute tolerance and projection checks](frost-line/FloorResults.md) | `python frost-line/test_floor_report.py` |
| Can one spectral blend follow a single rise and fall? | [Time order and temperature ties](frost-line/OrderResults.md) | `python frost-line/test_order_report.py` |
| Does recent warming reduce the steepest required response? | [Trend and rotation controls](frost-line/TrendResults.md) | `python frost-line/test_trend_report.py` |
| Can losing a reading erase a flag’s advantage? | [Omission results](frost-line/SkipResults.md) and [single-block proof](frost-line/SkipLemma.md) | `python frost-line/test_skip_report.py` |
| How much relief can a fixed response to rain explain? | [Repeated doses and uncertain tray identities](rainfall-memory/README.md) | `python rainfall-memory/test_triplets.py` |
| What does the measured surface area say about normal compression? | [The cost of flattening a patch and the missing change](rainfall-memory/Normals.md) | `python rainfall-memory/relief_normals.py` |
| How much choice remains after matching temperature? | [Five soil pairs and the effect of fixing the moisture groups](repeat-support/Results.md) | `python repeat-support/ledger.py` |
| Is the mean detector direction enough? | [Bounds without symmetry](centroid/Results.md) | `python centroid/measure.py` |
| What do ten-pass inspections miss? | [Measured surface volume after repeated traffic](traffic/README.md) | `python traffic/measure.py` |
| Can a fixed bias explain differences between field methods? | [Volume changes on the UAT plot](traffic-spectrum/Results.md) | `python traffic-spectrum/verify.py` |
| Can separate return estimates describe one history? | [Interpolation bound](return-grid/Centre.md) and [measurement plan](return-grid/Plan.md) | `python return-grid/test_centre.py` |
| How much extra tolerance did intermediate surveys require? | [Observed volumes and fixed interpolation](return-grid/Results.md) | `python return-grid/check_grid.py` |
| Can one batch reproduce five visits? | [Action timing and two recovery rates](trampling/Timing.md) | `python trampling/test_visits.py` |
| Do extra recovery rates always identify a trail history? | [Cancellation across sites](trampling/Patch.md) | `python trampling/test_patch.py` |
| Can a reference resolve the ambiguity? | [Exact calibration bound](trampling/Calibration.md) and [material test plan](trampling/ReadoutPlan.md) | `python trampling/test_calibration.py` |
| Can equal patch averages conceal a later difference? | [Return during a skip](trampling/Return.md) | `python trampling/test_return.py` |
| Can the same overflow leave a pond empty or full? | [Storage and transfer](spill/Storage.md) and [action timing](spill/Queries.md) | `python spill/test_transfer.py` |
| What does a wet bank remember after a skip? | [Shoreline results](spill/ShoreResults.md) | `python spill/report_shore.py` |
| Can an opening change which wet marks survive? | [Passage timing](spill/GateResults.md) and [drying clocks](spill/PassageLemma.md) | `python spill/report_gate.py` |
| Does the timing effect survive uncertainty in terrain heights? | [Three robust histories](spill/DatumResults.md) | `python spill/audit_datum.py` |
| Must one bank site retain a difference? | [Four terrain settings](spill/Pointwise.md) | `python spill/check_pointwise.py` |
| Can an exact total hide a poor drying clock? | [Geometric fit](spill/ClockBound.md) | `python spill/audit_clock_fit.py` |
| Which dry intervals can actually occur? | [Site ordering and drying](spill/ReachableClock.md) | `python spill/test_reachable_clock.py` |
| When does a state error constrain a material? | [Response bounds](spill/ResponseResults.md) | `python spill/report_response.py` |
| Can slope geometry improve the normal bound? | [Product and chord](spill/ChordResults.md) | `python spill/report_chord.py` |
| Does the drift ranking hold for a family of roughness laws? | [Quadratic laws](spill/RankingResults.md) | `python spill/report_ranking.py` |
| Can moving one bend reverse the ranking? | [Single change of slope](spill/HingeResults.md) | `python spill/report_hinge.py` |
| Can the slope decrease many times? | [Study guide](spill/README.md) and [concavity results](spill/ConcavityResults.md) | `python spill/concavity_score.py` |
| Can every edge miss a reversal? | [Five invented pairs](spill/ThreeDrops.md) | `python spill/test_three_drops.py` |
| Which reference helps the two ice materials? | [Readout results](trampling/Readout.md) | `python trampling/check_readout.py` |
| Can the last direction explain a rise after traffic? | [Measured volumes and optimal offsets](pass-direction/Results.md) | `python pass-direction/study.py` |
| Can nightly light choices preserve every material ranking with 95% probability? | [Lower bound on ranking reversals](moments/README.md) | `python moments/measure.py` |
| Can a coverage match conceal action order? | [Spatial stamp and wash](footprint/README.md) | `python footprint/replay.py` |
| What if only one branch can take another action? | [Separation horizons](contact/ActionProbeResults.md) · [Archive widths](contact/ActionCountResults.md) | `python contact/action_count_score.py` |
| How do the labels fit into bytes? | [Encoder and storage costs](contact/ActionCodec.md) · [Sharing across sites](contact/SharedArchive.md) | `python contact/test_action_pack.py` |
| Can two bytes preserve a nearly flat normal? | [Angular errors](contact/NormalCellsResults.md) · [Two-channel results](contact/TwoChannelResults.md) · [Constant component](contact/ConstantZ.md) | `python contact/test_constant_z.py` |
| Can a simulated indentation outlast its display record? | [Isolated contact pilot](contact/PilotPlan.md) | [Results from nonpublic logs](contact/PilotResults.md) |
| Can sparse readings distinguish unloading from release? | [Results from nonpublic logs](contact/SamplingResults.md) · [Sampling protocol](contact/SamplingPlan.md) · [Counting clock phases](contact/Aliasing.md) | `python contact/test_sampling.py` |
| Can the film disappear in only one branch? | [Contact and omission at a fixed wash time](contact/README.md) | `python contact/compare.py` |
| Do hidden film depths change the material response? | [Matched roughness and normal comparisons](contact/AppearanceResults.md) | `python contact/appearance.py` |
| Is the signed depth map enough to shade the stamp? | [Common drying and missing depths](contact/CommonResults.md) | `python contact/common_loss.py` |
| Should a probe keep both readings? | [Depth and position uncertainty](contact/PositionResults.md) | `python contact/position.py` |
| Can the best physical history contradict the reading? | [Feasible histories and constrained errors](contact/AdmissibleResults.md) | `python contact/verify_admissible.py` |
| Do two possible histories suffice after another time skip? | [Normal maps after drying and washing](contact/ContinuationResults.md) | `python contact/verify_continuation.py` |
| Does the result hold for an approximate shader? | [Fitted predictions and worst-case error](contact/TransferResults.md) | `python contact/verify_transfer.py` |
| How much shader error can change the decision? | [Decision margin and prior work](contact/RecoveryScope.md) | `python contact/test_recovery_scope.py` |
| Can different measurements conceal equally large roughness errors? | [Worst-case comparisons](contact/CoverResults.md) | `python contact/verify_cover.py` |
| Which site recovered first? | [Recovery without site labels](site-link/Results.md) | `python site-link/measure.py` |
| How much misalignment changes the winner? | [Shared and separate translations](shift/Results.md) | `python shift/measure.py` |
| Does one alignment favour a material at both times? | [Joint rankings on the synthetic film](shared-shift/Results.md) | `python shared-shift/study.py` |
| What if the two axes of registration error are dependent? | [Fixed marginal distributions and joint wins](registration-law/Results.md) | `python registration-law/calibrate.py` |
| Did the object lift, the trace expire or the effect disappear? | [Contact evidence checks](contact/Evidence.md) | `python contact/test_witness.py` |
| Can rounded contact readings identify when a mark faded? | [Resolution results](contact/ResolutionResults.md) | `python contact/rounded.py` |
| Can a mark return between quiet readings? | [Conditional rate bound](contact/Between.md) | `python contact/test_between.py` |
| Can a missing visit conceal a rebound? | [Possible loss intervals](contact/Intervals.md) | `python contact/test_gaps.py` |
| Could relief alone change the light response? | [Slope uncertainty](contact/Relief.md) | `python contact/test_slopes.py` |
| Do different light pairs agree? | [One normal and one diffuse gain](contact/Opposed.md) | `python contact/test_paired.py` |
| Could timing alone mimic tilt? | [Sweep order and shutter duration](contact/Sweep.md) | `python contact/test_timing.py` |
| Do solver timing and lamp order interact? | [Crossed acquisition study](acquisition/README.md) | `python acquisition/study.py` |
| Can light changes expose a misplaced texture? | [Spatial averaging](acquisition/Footprint.md) | `python acquisition/spatial.py` |
| How much noise does recovery amplify? | [Four-footprint inversion](acquisition/Noise.md) | `python acquisition/inverse.py` |
| When does extrapolation add timing error? | [Byte thresholds](acquisition/Threshold.md) | `python acquisition/speed.py` |
| Does a longer exposure hide frost rounding error? | [Averaging after shading](acquisition/ShutterResults.md) | `python acquisition/finite.py` |
| Can the more accurate snapshot reproduce its own exposure less faithfully? | [Two targets at the same closing time](acquisition/TrailingResults.md) | `python acquisition/trailing.py` |
| Can pooled image error pick the wrong exposure for the weather effect? | [Twelve weather pairs](acquisition/WindowResults.md) | `python acquisition/window_grid.py` |
| Can a wrong normal predict every excluded light? | [Timing confound](contact/Withheld.md) | `python contact/test_missing.py` |
| Can a save preserve the wrong state? | [Early eviction and restart](restart/README.md) | `python restart/check.py` and `python restart/audit.py` |
| Can scoring miss stale predictions? | [Constructed heater pair](intervention/README.md) | `python intervention/test_pair.py` |
| Does a clear plate still carry water? | [Two-cycle mass balance](interaction/Carryover.md) | `python interaction/carryover.py` |
| Can scale drift change the measured interaction? | [Sequential weighing](interaction/Readout.md) | `python interaction/balance.py` |
| Can derived density change which predictor wins? | [Weighting linked measurements](interaction/Weights.md) | `python interaction/derived.py` |
| What survives losing specimen identity? | [Paired snow reflectance measurements and attribution](interaction/Cores.md) | `python interaction/pairing.py` |
| Does an offset reconcile track depth measurements? | [Field summaries and calibration limits](contact/Depths.md) | `python contact/track.py` |
| How old is a wheel track at each scan position? | [Timing, spacing and smoothing](contact/WheelScan.md) | `python contact/wheel_scan.py` |
| Does a tracked grain measure the slope at a fixed site? | [A calculation from published sand displacement fits](transport/Results.md) | `python transport/sheet.py` and `python transport/precision.py` |
| Can the instrument outlast the physical effect? | [Calibration and persistence](contact/Recovery.md) | `python contact/lag.py` |
| Can a pixel depth error conceal an action? | [Subpixel contact test](ray/README.md) | `python ray/check_ray.py` |
| Can the measurement separate state, material and image changes? | [Calibration controls](calibration/README.md) | `python calibration/test_calibrate.py` |
| Can clipped highlights reveal a signed response? | [Saturation bounds](calibration/Signs.md) | `python calibration/clipping.py` |
| Do both views observe the same ice? | [Synthetic visibility controls](observability/README.md) | `python observability/test_validate.py` |
| Are all four observations comparable? | [Action timing, site registration and support](observability/Quartet.md) | `python observability/test_quartet.py` |
| Can a missing reference normal reverse the ranking? | [Geometry of possible references](observability/Hidden.md) | `python observability/hidden.py` |
| Does repeated state constrain a missing material trace? | [Prospective sensitivity check](observability/TracePlan.md) | `python observability/test_trace.py` on invented examples |
| How much does linking equal inputs protect the ranking? | [Normal and roughness sensitivity](observability/TraceResults.md) | `python observability/trace_sensitivity.py` |
| What if material changes are rate limited? | [Frost response bounds and design](observability/RatePlan.md) | `python observability/test_rate.py` and `python observability/test_rate_site.py` |
| Did the rate limit keep the same winner? | [Rate results](observability/RateResults.md) and [a geometric limit](observability/Tangent.md) | `python observability/rate_comparison.py` and `python observability/audit_rates.py` |
| How much detail survives in three maps of frost? | [Exploratory raw arrays](texture/Pilot.md) | `python texture/pilot.py` |
| Does that comparison survive block compression? | [Frozen plan](texture/Plan.md) and [eight-phase results](texture/Results.md) | `python texture/measure.py` and `python texture/audit.py` |
| Can a compact material capture the effect of defrost under different weather histories? | [Protocol](texture/InteractionPlan.md) and [four-branch results](texture/InteractionResults.md) | `python texture/replay.py` and `python texture/check_replay.py` |
| Should each block be chosen for endpoint accuracy or for preserving changes? | [Mixed encoding protocol](selector/Plan.md) and [results](selector/Results.md) | `python selector/study.py` and `python selector/audit_report.py` |
| Why did the ranking reverse across a block? | [Choice of blocks and sampling positions](selector/Placement.md) | `python selector/allocation.py` |
| Can a single height texture carry a change in shading normals? | [Discrete geometry protocol](hodge/Plan.md) and [measured coding errors on a synthetic stamp](hodge/Results.md) | `python hodge/test_trace.py` and `python hodge/report.py` |
| Can we encode both branches without a free normal map? | [Paired geometry protocol](hodge/PairPlan.md) and [results](hodge/PairResults.md) | `python hodge/pair_score.py` and `python hodge/pair_audit.py` |
| Can a tiny stored difference force a large normal error? | [Tilt constraints and minimum correction](hodge/ChordFloor.md) | `python hodge/test_chord_floor.py` |
| Can we reduce storage for paired normals without changing any decoded bytes? | [Lossless results](hodge/FoldResults.md) | `python hodge/test_fold_report.py` |
| Does the effect of a stamp survive a change in texture layout? | [Paired BC5 results](hodge/BlockResults.md) | `python hodge/test_block_report.py` |
| Can copies of the edge alter a lighting comparison? | [Padding results](hodge/PadResults.md) | `python hodge/test_pad_report.py` |
| Can neighbouring errors reverse a lighting comparison? | [Spatial error results](hodge/CoherenceResults.md) | `python hodge/test_coherence_report.py` |
| Can choosing texture indices from normals alone improve lighting? | [Footprint results](hodge/RefineResults.md) | `python hodge/test_refine_report.py` |
| Does the same texture win over a range of footprint widths? | [Width results](hodge/WidthResults.md) | `python hodge/test_width_report.py` |
| What is the trade-off at fixed texture size? | [Compression research note](article/Footprint.md) | `python article/test_footprint.py` |
| Can identical bytes give different normals? | [Separating the payload and the decoder](hodge/DecoderResults.md) | `python hodge/decoder_cross.py` and `python hodge/decoder_audit.py` |
| Does coding the normal change help after shading? | [Paired lighting results](hodge/PairLightResults.md) and [diffuse controls](hodge/DiffuseControl.md) | `python hodge/pair_light_score.py` and `python hodge/pair_light_audit.py` |
| Can saving a preview change the later stamp? | [Recording schedules and a failed rounding check](hodge/VisitPlan.md) | `python hodge/test_visit_boundary.py` and `python hodge/test_visit_score.py` |
| Does the mark depend on which observation we saved? | [Recording results](hodge/VisitResults.md), [two-site example](hodge/VisitExample.md) and [fixed grids](hodge/VisitLattice.md) | `python hodge/visit_score.py` and `python hodge/visit_verify.py` |
| Can exact correction hurt the change between surfaces? | [Identical bytes, opposite choices](hodge/PoleWitness.md) and [protocol](hodge/PolePlan.md) | `python hodge/test_pole_mask.py` |
| What changed across the stamp? | [Local reversals](hodge/PoleResults.md) and [uncertainty on an arc](hodge/PoleRadius.md) | `python hodge/pole_score.py` and `python hodge/pole_verify.py` |
| Do error lengths determine whether a correction helps? | [Equal lengths and opposite effects](hodge/ErrorCircle.md) and [field protocol](hodge/CirclePlan.md) | `python hodge/test_error_circle.py` and `python hodge/test_circle_field.py` |
| Which bound could establish the overall gain? | [Field results](hodge/CircleResults.md) and [limit near the pole](hodge/CircleGain.md) | `python hodge/circle_score.py` and `python hodge/circle_verify.py` |
| What extra information can resolve the local sign? | [One adaptive diffuse measurement under a known angle](hodge/Projection.md) | `python hodge/test_projection.py` |
| Can slope histograms at every spacing detect a changed surface? | [Bounds from profile deviation](hodge/Profile.md), [registered shading](hodge/Offsets.md) and a [comparison with incomplete location data](hodge/Rank.md) | `python hodge/test_profile.py` and `python hodge/test_offsets.py` |
| Can one misplaced pair change the winning code? | [Correspondence across nine visits](hodge/Swap.md) and [eligible neighbours](hodge/swaps.svg) | `python hodge/audit_swap.py` |
| What can reproducing a compressed map rule out? | [Exact inputs and independent observations](hodge/Replay.md) | `python hodge/reencode.py` and `python hodge/audit_reencode.py` |
| How much do block layout and padding change the byte count? | [Stamp storage arithmetic](hodge/Storage.md) | `python hodge/test_storage_layout.py` |
| Could a different height fit recover the normals? | [Lower bound and finite-input checks](hodge/Normals.md) | `python hodge/normal_bound.py` and `python hodge/certificate.py` |
| Where must the height decoder miss? | [Local loop bound](hodge/Local.md) | `python hodge/test_local_loop.py` |
| Does spatial clustering save bytes after quantization? | [Lossless storage protocol](hodge/StripPlan.md) | `python hodge/test_strip_record.py` |
| Which records actually got smaller? | [Reversible storage results](hodge/StripResults.md) | `python hodge/strip_score.py` and `python hodge/strip_table.py` |
| Does ordinary compression explain the saving? | [Storage and lookup protocol](hodge/SeekPlan.md) | `python hodge/test_seek.py` |
| What does one archived visit cost to read? | [Storage and retrieval results](hodge/SeekResults.md) | `python hodge/seek_report.py` and `python hodge/test_seek_report.py` |
| Does the block grid affect the result at an unchanged site? | [Protocol](texture/OffsetPlan.md) and [all sixteen positions](texture/OffsetResults.md) | `python texture/offset_scores.py` and `python texture/check_offsets.py` |
| Which part of the result held across every alignment? | [Pooled error bounds and two unit-normal examples](texture/Averaging.md) | `python texture/test_ranges.py` and `python texture/test_averaging.py` |
| Can two views aimed at the same spot sample different soil? | [Probe geometry](observability/Cone.md) | `python observability/cone.py` |
| Can a later point reading label the road in an earlier image? | [Water-film bounds and limits of spatial matching](observability/RoadFilm.md) | `python observability/road_bounds.py` |
| Can overlapping averages rule out a tie? | [A feasible field and a proof of the limit](observability/Footprint.md) | `python observability/test_footprint_lp.py` |
| Does one camera pose support the comparison? | [Shared registration bounds](observability/Bounds.md) | `python observability/shared.py` |
| Can switching site labels reverse a ranking? | [Arrival frost and material sensitivity](sensitivity/Sites.md) | `python sensitivity/identity.py` |
| What could the predictor know at issue time? | [Evidence and timing checks](availability/README.md) | `python availability/test_evidence.py` |
| Can an early timestamp disclose a future event? | [Recording duration](availability/Duration.md) | `python availability/stopping.py` |
| Can later scans change an earlier ice mask? | [Registration and temporal smoothing](availability/Smoothing.md) | `python availability/smoothing.py` |
| Can a fitted parameter reveal how the experiment ends? | [Snow calibration and changes in liquid water](availability/Capillary.md) | `python availability/capillary.py` |
| Are nights and surface patterns held out together? | [Assignment trace](availability/Transfer.md) | `python availability/assignment.py` |
| Can a planned split hold out storms, surfaces and paths together? | [Source groups](split/Results.md) with [arrival checks](split/Inventory.md) and [independent signs](split/Resolution.md) | `python split/test_audit.py` and `python split/resolution.py` |
| Can four sampled combinations represent sixteen? | [Crossed sampling design](availability/Crossing.md) | `python availability/crossing.py` |
| How does a table compare at similar size? | [Matched material control](lookup/README.md) | `python lookup/trial.py` |

The single training commands in the subfolders can replace stored outputs. Use the top-level runner for a clean reproduction.

## Scope

For a possible independent lighting test, see [what Columbia’s drying-rock release can establish](staf/README.md) and [how much lighting geometry survives a missing lamp](staf/Geometry.md). We checked the rig specification only.

A [two-visit lighting example](staf/TwoVisits.md) shows how six lamps can give identical readings for two different changes in normal direction. Run `python staf/test_two_visits.py` for the constructed cases. A [third state](staf/ThreeVisits.md) can break the ambiguity. Run `python staf/test_three_visits.py` to check the conditions.

The [site uncertainty protocol](staf/SitePlan.md) asks where a change of position could invalidate the lighting test. Run `python staf/test_site_quartic.py` for the synthetic checks. The [recorded geometry](staf/SiteResults.md) loses the six-lamp guarantee somewhere within the 1% ball.

This repository contains the public research package, including synthetic data exports, fitted arrays, code, reports and a working paper. The original windshield simulator, game project, assets and recordings are excluded. The [pond cell equations](transition/cell.py) run independently in NumPy. The study has no external validation on real ice or moving game footage.
