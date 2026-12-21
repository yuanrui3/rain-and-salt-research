# Testing history-conditioned neural materials in motion

Prospective study · 18 December 2026. The [coupling](coupled/Plan.md), [matched material comparison](lookup/Plan.md) and [transition model](transition/Plan.md) are exploratory CPU experiments. Their design notes document the original decisions and are not independent preregistrations.

## Paired histories and reference data

Begin with the paired frost experiment for continuity. A second process should include actual contact, such as a print in sand or a tread on melting snow. Verify the simulation's time horizon, storage capacity and identity rules first. A trace removed by an eviction rule cannot be counted as weathering.

| Pair | What changes | What should happen |
|---|---|---|
| Same weather and actions, changed time subdivision | Compute one update, then replay as 2, 4 and 8 pieces with no new observations. Preserve crossing events exactly. | State and material response should agree up to measured integration and render noise. |
| Reordered forcing | Reverse wet and cold blocks. Match block content, total duration, final weather and camera. | Match the reference difference in magnitude, sign and location. Include histories with reversed signs or very small gaps. Report missing support if the model generating labels cannot supply them. |
| [Spaced visits](trampling/Timing.md) | Keep pass counts fixed. Vary visit times separately from solver boundaries. | Record time since first and last disturbance at a common assessment. Preserve visits exactly when testing numerical consistency. |
| Player intervention | Compare parked versus defrost, or wash before versus after contact. Hold weather and camera fixed for action comparisons. | Preserve the changing footprint of the effect. Limit corrections to the affected material. |
| Washout | Continue both histories until the reference agrees after thaw or erosion. | The renderer must release obsolete detail. |
| Repeated view | Replay an unchanged state with a locked camera, then orbit and return. Reserve light directions that pass [independent tilt and roughness checks](relighting/Plan.md). | Keep material features stable in surface coordinates. Allow legitimate changes in reflection, lighting and occlusion. |

Anchor paired labels to a converged physical replay, with an independent step-size check. Use registered high-detail physical material references with known lighting for supervised appearance, and independent real footage or photographs for realism judgments. Do not interpret agreement with the engine’s own shader as photorealism. A still cannot establish temporal stability.

**20 December clarification for future comparisons.** For a locked view, [check all four cells together](observability/Quartet.md) before comparing two histories across two update schedules. Match applied event times and order to the planned physical history independently of update boundaries. Require the same registered site in all four observations for a visual interaction. Retain zero-support points, mask changes and missingness separately. A fixed-state view test alone does not establish this pairing.

For a feature observed in two regions on the same clock, [separate first presence from the start of the final observed run](observability/Order.md). Fix the presence criterion and follow-up before scoring. Keep the feasible joint states of both regions at each visit. An obscured visit does not indicate absence.

Before comparing views, require [fixed-state metadata](observability/README.md), [independent channel controls](calibration/Plan.md) and consistent [depth sampling](ray/README.md). Record how geometry certifies visibility at the continuous anchor. A matching set of pixel-centre IDs alone is insufficient. If visibility cannot be verified, retain the physical comparison and report the missing visual evidence.

For new patch measurements, [compare the joint weights over sites and acquisition times](observability/Sampling.md) before opening the labels. Record each instrument's calibrated interval, spatial response, source observation ID and group. Use one score per probe reading and group related runs together. If the measurements cover different sites or times, retain the discrepancy and withhold the direct score until the prediction can be evaluated on the same support.

Check that the [footprint of a tilted probe](observability/Cone.md) stays on the sample. Record the optical origin, pose and calibrated angular response for each band. Aiming both views at the same point can leave different area weights.

For the [exposure sensitivity grid](acquisition/WindowPlan.md), compare agreement at the closing instant with agreement over the matching exposure. Keep the pooled image error separate from the error in the interaction between update timing and weather order.

For a squared interaction score, accumulate the squared signed difference of differences on matched samples within each independent group. Retain the total weight, support identifiers and directional errors. [Individual error summaries](scope/Margins.md) can conceal the interaction. Preserve the original branch data when location or sign is part of the evaluation. The [reporting audit](scope/ArchivePlan.md) asks which known comparisons could still be decided from three aggregate mean squares.

If the two clocks have an independently bounded constant offset, use [one shared delay](observability/Clock.md) across all readings and methods on the same clock. Report whether alignment is possible and whether it holds throughout the calibration interval. Keep the nominal decision and never fit a delay to evaluation outcomes.

When independently calibrated rates of signal change are available, [bound the effect of finite exposure](observability/Exposure.md) separately for a linear scalar reading. Keep each registered site’s spatial weight fixed. Apply a single delay to the whole observation and compare fixed predictions against one common target interval.

A [road sensor](observability/RoadFilm.md) may reach a site after the camera sees it. If the measurement is a point value and both spatial and temporal rates are independently bounded, report the range of possible earlier values separately from the direct score. Apply any category thresholds to the appropriate substrate. Keep uncertainty in a segment average distinct from uncertainty at its centre.

## What information does each prediction use?

Declare a [forecast, forced replay or endpoint rendering](availability/Plan.md) before comparing errors. A known weather path can test dynamics without testing the ability to forecast that path. A final coverage mask can isolate the appearance calculation while supplying part of the state a forecast would need to predict. Trace derived inputs back to their observations and release times. Compare methods with the same information.

The [input checker](availability/README.md) distinguishes a coverage prediction computed from available inputs from a final mask supplied by the evaluator. It follows declared dependencies only. The [runtime test design](availability/Boundary.md) separately checks whether labels can affect their own excluded predictions.

## Experiments

1. **Dynamics.** Compare the current solver at fine and coarse resolution, the existing order-bit baseline, a recurrent sequential model and a learned update over variable intervals. Include unordered and last-weather baselines. Give each history-aware method the same forcing path. Test the effect of removing each loss on absolute state, consistency under subdivision and paired physical differences.
2. **Appearance.** Cross the state source (fine solver, coarse solver, learned state) with the renderer (ordinary material, learned material). Add image-only enhancement at the same resolution, then disable state conditioning in the learned material. The fine-state comparison isolates the renderer. The coarse-state learned renderer is the strongest practical baseline for the full system.
3. **Transfer.** Hold out complete source storm families, initial surface instances and camera paths. Keep every variant of a paired scene together. Compare unseen durations and trajectory shapes. Reserve a second material process for a separately reported transfer test. Distinguish retraining from zero-shot transfer. The existing 768 frost pairs remain exploratory.
4. **Reference packet.** Save build and material hashes, initial state, timestamped weather and interventions, model parameters, actual update times, camera calibration, fixed exposure and lighting, surface identity, physical fields, footprint support, normal and roughness maps, depth, motion and clean RGB. Keep engine-only targets out of learned inputs. Keep variants of a given test on the same build. Reuse approved recordings only if the necessary signals were saved.

Before creating a new joint transfer set, [check the proposed source assignments](split/Results.md). All matched examples that share a storm family, initial surface, camera path family or protected parent must stay together, including indirect links. Assign sources first and cross them within each side. A full crossing can leave no admissible test set if every example must be used. Retain narrower tests of unseen weather or unseen surfaces under their own labels. Do not use the joint test for tuning. [Reconcile arrivals](split/Inventory.md) against the full frozen plan and prior-use record before any outcome checks. Missing examples cannot clear a source conflict.

For the synthetic lighting diagnostic, distinguish whole-night exclusion from material calibration and from reuse of sampling locations. The [current design](availability/Transfer.md) assigns one phase and one coordinate set per night. A [prospective crossed comparison](availability/Crossing.md) varies those two factors separately. It does not establish transfer to new materials.

## Endpoints and failure criteria

- **Direction 2.** Estimate state error, error in signed intervention differences, error after a long skip versus subdivided replay, and frequency of stale or invented effects. Report effects near zero separately. Denote simulator uncertainty using fine versus finer steps.
- **Direction 3a.** Measure surface registration, material changes outside support, reprojected temporal error on shared visible points, error of physical effect boundaries and blind preference for realism in randomized paired clips. Test unchanged geometry and contacts directly. Score view-dependent reflections separately from motion of attached detail. Report stale predictions before and after the authoritative support mask, since an external mask can hide a prediction error.
- **Together.** At matched quality, measure frame-time median and p95, time to advance the unobserved interval, peak memory and storage per surface. Include the cost of obtaining a summary of intervening events. Evaluate uncertainty over independent weather and surface groups, keeping correlated frames together.
- **Decision.** Freeze thresholds and run budgets using training-side noise, time and reference measurements before seeing held-out outcomes. A perceptual win with incorrect weather response, moving tracks or changed contact is a failure. If the coarse solver with learned rendering matches the full system at equal or lower cost, report that outcome and withdraw the claimed need for learned dynamics. If ordinary shading performs just as well, withdraw the neural enhancement claim.

## Before allocating GPU time

Confirm a licensed source of appearance supervision, stable material coordinates and masks, a reproducible path for matched captures and a split manifest. Keep simulator agreement and realism judgments separate.
