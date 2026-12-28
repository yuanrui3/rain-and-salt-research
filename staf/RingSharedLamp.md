# Can a single lamp setting cause the errors?

Yes. Dim the overhead lamp by 1%, keep the four side lights unchanged and use reference templates on reference observations. **Eight of 96 panels give a strictly wrong order at that one setting.** Brightening the lamp by 1% instead gives six other errors. The nominal lamp gives none.

The [one-reading example](RingSparse.md) changed one recorded code. Here a single multiplier acts on all 16 unrounded overhead readings in a panel. The decoder still uses nominal templates and the maximum absolute code difference. A stricter test shares the same multiplier across the whole collection of 96 panels.

| Actual → bank | Always correct | Tie at worst | Can be wrong | Most wrong at one setting | At 0.99 | At 1.01 |
|---|---:|---:|---:|---:|---:|---:|
| Reference → reference | 30 | 52 | 14 | 8 | 8 | 6 |
| Reference → neural | 35 | 47 | 14 | 8 | 8 | 6 |
| Neural → reference | 30 | 53 | 13 | 7 | 7 | 6 |
| Neural → neural | 34 | 50 | 12 | 7 | 7 | 5 |

In each row the first three entries partition 96 panels. Every panel that could fail under independent vertical perturbations could also fail under a shared multiplier. The two endpoints caught every strict failure here. That was checked, not assumed. If the entire collection must use one setting, the 14 possible errors in the first row cannot occur together.

## Exact sweep

For unrounded linear brightness x, the transition to code c occurs at multiplier (c − 1/2)/(255x). Apply all transitions at the same multiplier before scoring, including transitions at 1.01. At 0.99 start from direct rounding. Between consecutive events the readings and the decision remain constant. Summing the changes in the number of errors at each event gives the count for a single common setting.

The [calculation](ring_shared_lamp.py) checks direct quantization at every event and every intervening midpoint. It recomputes all 96 decisions at the maximizing multiplier and checks nesting against the earlier independent test for each panel. The [output](ring-shared-lamp.txt) gives every minimum margin. Panel indices are surface, order (0 for AB, 1 for BA), and schedule (one step, four steps, continuous). The [plan](RingSharedLampPlan.md) concerns the same synthetic training surfaces. These are possible outcomes, without an assumed distribution for calibration error.

[Changing the decoder weight](RingWeight.md) tests the influence of the overhead reading after measurement.
