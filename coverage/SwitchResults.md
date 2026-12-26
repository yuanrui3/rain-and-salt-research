# Which cells suffice for the observed normal reversal?

For the [selected pair](SwitchPlan.md), each listed cell receives predicted coverage in both fits. Other cells retain reference coverage. Entries give higher minus lower normal drift in millionths. Negative margins below −0.001 in these units count as reversals.

| Predicted coverage | Neural | Analytic |
|---|---:|---:|
| none | +7.22183629 | +8.54717506 |
| late dry-first | +7.22183629 | +8.54717506 |
| late wet-first | +7.22183629 | +8.54717506 |
| late wet-first, late dry-first | +7.22183629 | +8.54717506 |
| early dry-first | +7.22183629 | +8.54717506 |
| early dry-first, late dry-first | +7.22183629 | +8.54717506 |
| early dry-first, late wet-first | +7.22183629 | +8.54717506 |
| early dry-first, late wet-first, late dry-first | +7.22183629 | +8.54717506 |
| early wet-first | -16.59805040 | -15.64045876 |
| early wet-first, late dry-first | -16.59805040 | -15.64045876 |
| early wet-first, late wet-first | -16.59805040 | -15.64045876 |
| early wet-first, late wet-first, late dry-first | -16.59805040 | -15.64045876 |
| early wet-first, early dry-first | -16.59805040 | -15.64045876 |
| early wet-first, early dry-first, late dry-first | -16.59805040 | -15.64045876 |
| early wet-first, early dry-first, late wet-first | -16.59805040 | -15.64045876 |
| early wet-first, early dry-first, late wet-first, late dry-first | -16.59805040 | -15.64045876 |

## Neural material

8 reversals, 0 ties and 8 positive margins.

Minimal reversing sets

- early wet-first

Cells in every reversal — early wet-first.

Adding one predicted cell removed a reversal on 0 directed edges.

## Analytic material

8 reversals, 0 ties and 8 positive margins.

Minimal reversing sets

- early wet-first

Cells in every reversal — early wet-first.

Adding one predicted cell removed a reversal on 0 directed edges.

These switches describe one previously identified synthetic exception. Hybrid inputs need not occur in a simulation. Run `python coverage/switch_score.py` to reproduce the calculation.
