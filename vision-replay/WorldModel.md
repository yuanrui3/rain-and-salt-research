# Did history predict the clearing, or did the simulator see a later frame?

Imagine a drop on the glass at the last recorded observation. A later frame shows clear glass. If a simulator gets that later frame as an input, rendering a clear windshield between the two observations may be a good reconstruction. It tells us little about whether a forecast made before the wipe would have predicted that transition.

## Two different time axes

The [openpilot 1.0 model card](https://blog.comma.ai/1.0release-model-card/) describes a driving policy using current and earlier inputs. The separate world model used for simulation also receives recorded later frames. This distinction matters for an offline test. No future input to the deployed driving policy is inferred here.

The public [worldmodel-4B interface](https://huggingface.co/commaai/worldmodel-4B) describes a sequence with five future anchors, nine history frames and the frame being generated. The mask orders the anchors before the history. A history token is therefore allowed to depend on later scene information even though it only reads earlier positions in the sequence. An allowed path establishes possible access. It does not establish that a particular learned output relies on the input.

**An ablation can fail even when the anchor array is empty at scoring time.** A cached representation of the past may already depend on the original anchors. A generated frame appended to history can carry that dependence into a later step. For a history-only comparison, independently rebuild every affected representation, including the cache and the generated prefix. Check timestamps for the images that went into latents and the availability of motion inputs. Removing the last direct connection is insufficient.

## What the proposed check adds

The **World Model evaluation** section of [comma's model card](https://blog.comma.ai/1.0release-model-card/) summarizes motion and image metrics and links to the full report. Recovery of a recorded trajectory or speed differs from the endpoint proposed here. We would time how long a generated image still shows an obstruction after an independent reference shows clear glass. An average image quality score cannot locate the start or end of a small local obstruction.

For a new study, report two comparisons separately.

* **Conditional reconstruction.** Hold the observed prefix, camera motion and random draws fixed. Vary only which later observation of the glass the simulator receives. Measure what changes near the glass and elsewhere. Label any edited future as a synthetic intervention. It need not be a plausible continuation. Do not count better agreement with a supplied future as forecast skill.
* **Forecasting from the prefix.** Require every observed ancestor to have been available at the decision time. Vary the withheld suffix and verify identical inputs and outputs through the decision. An implementation without a supported history-only mode is ineligible for this arm. Fabricating blank future inputs could move a conditional model outside its training distribution.

For either comparison keep the same independent labels, per-camera alignment, original drive and storm grouping, post-clearance alarm rates and obstruction misses. Record blade overlap separately. An unresolved event cannot be made precise by looking at the rendered sequence. Any later assessment on recordings needs its own predeclared inventory and permissions.

## Auditing a declared set of inputs

The [offline checker](anchor_inputs.py) accepts an inventory of named inputs. For recorded data, supply capture time and the time the observation was available, in integer milliseconds on one timeline. For a derived feature, list the actual inputs used to construct it. Reserve fixed inputs for constants established before the observation, such as the prespecified random seed. Include the narrow and wide cameras as separate named parents even when their timestamps and frame numbers coincide. Check [role and time agreement](Selection.md) in the original nanoseconds before reducing any timestamps to milliseconds.

The report distinguishes later captures from earlier captures that were unavailable at the cutoff. For a prediction at 2.000 s, a frame captured at 2.000 s and first available at 2.001 s belongs in the delayed category. Holding the reported prediction until 2.001 s changes the issue time. Do not backdate it. The reported wait is a lower bound from the recorded inputs alone. It does not budget computation or network delays beyond the declared availability times.

The [plan](AnchorPlan.md) fixes the cases. Run `python3 -IB test_anchor_inputs.py` to compare the dependency calculation with an independent reverse traversal. A conforming report only covers the supplied graph. If a cache is incorrectly presented as a constant, or a preprocessing pass is omitted, the checker has no way to discover the undeclared source.

For an additional check, prepare a separate list of allowed constants, camera receipts, required input relationships, prediction target and cutoff. The [recipe comparison](anchor_contract.py) checks these against the declaration. It is deliberately stricter than comparing the last arrival time alone. A later anchor could determine the maximum arrival time even when an earlier camera input is missing. Run `python3 -IB test_anchor_contract.py` for the [omission controls](ContractPlan.md). A match can still describe a future-conditioned reconstruction. Use the evidence times to distinguish that case from an earlier forecast.

This independent January 1, 2027 source review uses public descriptions only. No model weights, generated road video, additional recording or driving outcome are part of this check.
