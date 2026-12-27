# Separating physical change, material change and visible change

[Prospective design](Plan.md) · [Decision code](calibrate.py) · [Offline tests](test_calibrate.py) · [Report](results.txt)

A change in surface state can remain invisible in the image. A visible change can also occur when the state barely moves. To test claims about both together we need independent estimates of registration and measurement error. The procedure below is for deciding **what can be scored** before candidate predictions are opened.

## What the control cases show

Twelve invented reference pairs exercised the decision. Two sustained a joint comparison, one with an increase in state and one with a decrease. One pair had a state and material change with no image contrast beyond the instrument bound. A different pair had an image difference alone. The checker kept a change in ice coverage separate from shared-film comparisons. When both masks were clear it sent the pair to a leakage check. It withheld joint scores when samples were missing, clipped or occluded. The counts describe chosen examples and supply no estimate of how often this happens in a game.

The six channels were tested with 34 isolated calibration faults, 18 boundary and missing-value probes and 29 malformed or overlapping inputs. In each case only usable evidence survived. The software also recovered the known synthetic bounds when group order was reversed. The dyadic input values make equality tests exact. No real tolerances were inferred. A [combined fault check](ControlFaults.md) found that a missing control could hide a nonfinite value in the same record. The channel remained unavailable. A separate entry point rejects the malformed input.

## How to use the decision rule

1. Lock the configuration and the three disjoint source lists in the [plan](Plan.md). The caller supplies one record per independent group. Each group carries `family`, `surface`, `path` and `setting` identifiers. Group variants before calling the function. Do not split the same weather family, physical instance or trajectory across groups. IDs can enforce declared assignments only. They cannot prove independence.
2. Supply the units, positive rounding allowances and challenge sizes for all six channels. Use a verified bound on encoding error of the **difference** and include the chosen near/far range in the configuration. Fit on worst null-repeat magnitudes. Challenge on different groups using the weakest correctly signed perturbations. The complete input example is in `fixture()`. The owner of the measurement pipeline must provide challenge truth independently of the fitted renderer.
3. Keep all fitted bounds and failures. An independent null may equal its bound. A signal must strictly exceed it. A missing calibration withholds the affected channel. For each comparison supply only independent reference values through `eligible()`. Use the largest absolute axial residual over both views with its sign, and the maximum projected pixel error. Pixel and normal errors are nonnegative. The remaining signal contrasts use the same branch order throughout.
4. A joint observation requires a resolved state contrast, positive shared support, matched geometry and surface identity, at least one resolved material channel and resolved unclipped image contrast. Report normal and roughness status separately. The joint flag supplies no evidence for the absent channel. Record the separate state, boundary and leakage endpoints even if an image comparison is withheld. This status cannot test realism or human preference.

Run the [fixed-state checks](../observability/README.md) within each branch. This module works on grouped residuals, after the adapter verifies history and state, projections, visibility and the single allowed intervention. It cannot convert device depths, detect changed camera settings from an image or verify that a claimed offset was actually applied. A candidate omitting an eligible point must be recorded as a failure. It cannot redefine the reference subset.

## Reproduction

From the package root run `python -B calibration/test_calibrate.py` with assertions enabled. The top-level reproduction script compares the output to the archived report. All controls are constructed. Actual calibration requires independently recorded samples.
