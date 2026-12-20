# Two independent reasons the ice changes disappeared

**Changing the update time altered both ice thickness and rime in six of 328 histories. Every one of those six changes reached continuous frost. None survived either the coverage gate alone or byte rounding alone.** Looking only at the final shading would have missed a change in the physical prediction.

[Design published before the branch audit](https://github.com/yuanrui3/rain-and-salt-research/blob/335dce88d5ba6a03cdd8a88688346e7d6e7f86ae/visibility/Plan.md) · [Replay](measure.py) · [All results](results.txt)

## Where did the change go?

We reversed the same two steps of the uncorrected solver. Five histories fell in the [first freezing interval](../reachable/Reflection.md) and one in the second. The other 322 had unchanged thickness and rime. The six changes produced five nonzero wet-first minus dry-first response shifts across 164 pairs. RMS thickness drift was 0.000321 mm over individual histories and 0.000410 mm over paired responses.

In all six histories the reference gate was closed and both updates gave the same frost byte. No branch required subtraction against its partner to hide the change. To distinguish these explanations we varied the two inputs separately.

| Frost | Coverage | Changed inputs after gating, histories / pairs | Neural roughness response drift | Neural normal response drift |
|---|---|---:|---:|---:|
| Byte | Reference | 0 / 0 | 0 | 0 |
| Continuous | Reference | 0 / 0 | 1.24 × 10⁻¹⁷ | 2.43 × 10⁻¹⁸ |
| Byte | Fully open | 0 / 0 | 0 | 0 |
| Continuous | Fully open | 6 / 5 | 9.00 × 10⁻⁶ | 1.63 × 10⁻⁶ |

Only continuous frost with an open gate resolved drift in both channels for both materials. The analytic shader then gave 9.00 × 10⁻⁶ for roughness and 1.65 × 10⁻⁶ for normals. The tiny floating values with continuous frost and reference coverage coexist with exact equality of the gated inputs in the rational replay.

## Two ways a branch can lose sensitivity

Coverage uses the ten-second reference depth for the same history under both schedules. The clipped gate is zero for coverage codes 0 through 10. With nearest-byte rounding this occurs exactly when the unrounded coverage fraction is below 10.5/255. The [independent check](verify.py) evaluates the equivalent cubic inequality on the reference depth. With a closed gate both materials return roughness 0.09 and normal (0, 0, 1) regardless of frost.

Rounding acts on a different quantity, the predicted frost fraction. Every value below 1/510 encodes as zero. More generally, two different values in the same rounding interval supply the same byte to the material. A zero byte forces the clear material even if the gate is fully open. We check equality per history before subtracting the two weather orders, since equal shifts could otherwise cancel.

## Reproduction and limits

From the repository root run `python -B visibility/measure.py` and compare with [the full report](results.txt). For each input row the two count and RMS pairs describe individual histories and signed weather-order responses respectively. Render rows give branch RMS, response RMS and the two numerical decisions. The [readout](readout.py) keeps 16 registered sites per history and sums all three normal components before averaging squared distances. A value above 10⁻¹² counts as numerically resolved. The open gate is a diagnostic intervention.

The [exact replay](steps.py) starts from frozen binary states and rates, using rational step durations. We checked it against the reflected-step formulas, the [floating solver](../transition/cell.py), the stored thickness result, and the earlier material scores. All cases use the same 164 previously inspected synthetic pairs. We did not test whether a person would notice any of these differences or whether the solver predicts natural ice accurately.
