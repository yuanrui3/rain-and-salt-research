# Same frame numbers, different recordings

Two files can have the same local camera IDs, segment name and timestamps. In our [manufactured comparison](ComponentPlan.md), even the first complete replay key is identical across the two files. Only the recording identity distinguishes them. This matters if one review says clear and the other says obstructed.

The [adapter](component.py) takes a trusted roster of source recordings, schedules, replay keys and component assignments. A component groups observations that could share a drive or weather event. The caller must freeze this grouping independently of labels and forecasts. Each forecast row carries its component, recording, original key and predicted probability. Both review panels carry recording and camera receipts. The adapter checks these identities before assigning a unique internal index and computing [loss bounds](Unknown.md).

## How much can one missing label matter?

Take a component with one frame where A and B predict 0 and 1, and another with three frames where A and B always predict 3/4 and 1/4. Give the components equal weight. Lower Brier loss is better.

| Glass labels | Mean A minus B over known labels | Range over ready inputs |
|---|---:|---:|
| All clear | −1/4 | −1/4 |
| Only the first component obstructed | +3/4 | +3/4 |
| First component unknown, second clear | Undefined | −1/4 to +3/4 |
| All unknown | Undefined | −3/4 to +3/4 |

Pooling the four clear frames would give +1/8, reversing the winner. Omitting an entire component from both arms and both panels fails the roster check.

For one unknown label the width of the paired loss interval is twice the absolute difference between predictions. Divide by the number of ready frames in that component and by the number of components to get its contribution to the total width. The single frame in the first component contributes 1 if unknown. Each of the other frames contributes 1/6. This calculation assumes at least one ready frame per component and no restrictions linking unknown labels. It is a diagnostic after scoring. Do not choose labels or groups from the forecasts.

## Reproduction and limits

Run `python3 -IB test_component.py` with Python 3.10 or newer. The [test](test_component.py) covers all 81 assignments of clear, obstructed and unknown across four images. The unknown cases use a blade dispute. An independent enumeration of shared binary labels agrees with both endpoints, and the width identity holds throughout. A glare dispute alone leaves a verified glass state usable.

Within a source the check assumes one clock, rejects overlapping 50 ms anchor windows and rejects identical exposure intervals for the same camera. A frame counter may restart in a different segment. These checks cannot authenticate a source, discover copies under new names, detect a changed payload behind a valid receipt or establish independence across drives. They give no estimate of behavior on real footage.
