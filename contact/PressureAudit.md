# What the pressure averages missed

One of the 843 loaded intervals in the [isolated numerical pilot](PilotResults.md) fell below the deformation threshold. The other 842 exceeded it. None equaled it or came within 0.001 Pa. The earlier [summary bounds](PressureTotals.md) allowed 1 through 812 below threshold. Resolving that ambiguity required the individual readings.

Averaging pressure over the loaded ticks before applying the threshold reduced the reconstructed indentation by **0.034095 µm** over the full record. The dense reconstruction was 209.903271 µm. Both remained above the 1 µm reporting threshold. The calculation used the same already simulated pressures throughout. It did not feed a changed tile height back into contact.

## Results by observation period

Each tick lasted one millisecond. We partitioned all 4,000 ticks at each offset, including partial windows at the edges. Only loaded ticks contributed to a window's pressure sum and count. Each row reports the two hit runs, which agreed exactly. Both misses had no loaded ticks and zero depth throughout.

| Period in ticks | Offsets tested | Offsets with shortfall above 10⁻⁹ µm | Minimum shortfall (µm) | Maximum shortfall (µm) |
|---:|---:|---:|---:|---:|
| 1 | 1 | 0 | 0 | 0 |
| 8 | 8 | 8 | 0.034095 | 0.034095 |
| 9 | 9 | 9 | 0.034095 | 0.034095 |
| 10 | 10 | 10 | 0.034095 | 0.034095 |
| 16 | 16 | 16 | 0.034095 | 0.034095 |
| 17 | 17 | 17 | 0.034095 | 0.034095 |
| 33 | 33 | 33 | 0.034095 | 0.034095 |
| 50 | 50 | 50 | 0.034095 | 0.034095 |
| Whole record | 1 | 1 | 0.034095 | 0.034095 |

## A check using only the excess and deficit

In one window let E be the sum of positive pressure excesses above 1,000 Pa and D the sum of positive deficits below it. Summing the individual updates gives E in pressure units. Thresholding once after summation gives max(E − D, 0). The lost amount is therefore min(E, D). Multiply by 0.0001 to convert to micrometres under the stipulated rule with no cap activation. The total deficit was 340.94709 Pa summed over loaded ticks. Every tested period longer than one tick grouped that deficit with enough excess to cancel it. This pattern depends on the particular stream.

For a control, repeat the two loaded pressures 500 and 1,500 Pa twenty-one times. A single window gives zero reconstructed indentation. Thresholding each tick gives 1.05 µm, enough to change the decision against a zero-depth control. This constructed sequence illustrates the arithmetic only.

## Evidence boundary

The [retrospective plan](PressureAuditPlan.md) was fixed locally before computing the new counts and published afterward. The private replay rechecked both manifests, the existing physical reader, force divided by nominal projected area, per-tick changes and the final accumulated depth. Independently accumulated excesses and deficits agreed with the window calculation to within 10⁻¹² µm. These checks reuse one numerical experiment under two storage policies. They do not measure real soil or establish a visible effect.

The [public implementation](pressure_windows.py) accepts a dense sequence in which an unavailable pressure on a verified unloaded tick is represented by `None`. A missing observation must be rejected before using this interface. Run `python -B contact/test_pressure_windows.py` for [invented checks](test_pressure_windows.py) including all streams of one through six ticks over four symbols. The public tests cannot regenerate the private pilot.
