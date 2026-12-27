# Missing and malformed controls in the same record

A missing control can hide a nonfinite reading from the [original input check](calibrate.py). In 84 constructed cases with both faults in the same channel and verification group, the checker marked the channel missing and raised no exception. Put the faults in different groups and all 84 inputs were rejected.

**No faulty channel was marked verified.** In 24 of the same-group cases the example still qualified for a joint comparison. Those cases lost one material channel while the other remained usable. Neither the state nor the geometry nor the light channel can be replaced that way.

## What the original checker did

The [audit](ControlFaultsPlan.md) starts from the published positive example. In each verification record, choose two different controls in order. Make one missing and give the other NaN, positive infinity or negative infinity. The signed channels have three fields each, the unsigned channels two. We keep the same indexing for single-fault controls, so those rows include repeats. Each row counts attempted inputs, without treating them as independent trials.

| Channels | Faults | Inputs | Rejected | Affected channel verified | Missing | Joint eligible |
|---|---|---:|---:|---:|---:|---:|
| signed | missing | 72 | 0 | 0 | 72 | 18 |
| signed | invalid | 72 | 72 | 0 | 0 | 0 |
| signed | separate | 72 | 72 | 0 | 0 | 0 |
| signed | same | 72 | 0 | 0 | 72 | 18 |
| unsigned | missing | 12 | 0 | 0 | 12 | 6 |
| unsigned | invalid | 12 | 12 | 0 | 0 | 0 |
| unsigned | separate | 12 | 12 | 0 | 0 | 0 |
| unsigned | same | 12 | 0 | 0 | 12 | 6 |

For example, leave the positive roughness control missing and set the negative control to infinity. The original checker stops examining that record after seeing any missing field. It withholds roughness. The normal control still passes, so the positive example can qualify using normals alone.

## A separate check before calibration

The [stricter entry point](control_faults.py) validates all supplied scalar fields in each verification record before applying the original missingness rule. It rejects the entire malformed input. All 252 attempts containing a nonfinite value were rejected. The 84 missing-only attempts preserved the full original calibration and eligibility results. Reversing the order of groups left the decisions unchanged.

Run `python -B calibration/test_control_faults.py`. The [test](test_control_faults.py) checks each case against the field schema and reruns the original tests. This additional entry point assumes the original grouped record structure. It does not check raw image alignment or assign physical thresholds. The original study and its release checks remain unchanged. A [separate check of matched samples](PatchResults.md) follows missing pixels from the input to the joint decision.
