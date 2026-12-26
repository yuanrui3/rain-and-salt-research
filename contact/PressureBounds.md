# Equal event times and impulse can conceal different indentation

The [window summary](Windows.md) preserves contact events. Does adding total impulse and peak pressure also determine the response? Consider the [pilot's stipulated update](PilotPlan.md) with a fixed projected area, 1 ms ticks, no recovery and an initially flat tile. Use invented positive pressures in units of 250 Pa. Each unit above the four-unit threshold contributes 0.025 µm of indentation per tick, until the 2 mm cap.

| Four consecutive loaded ticks | Sum | Peak | Sum above threshold | Indentation |
|---|---:|---:|---:|---:|
| 8, 4, 4, 4 | 20 | 8 | 4 | 0.1 µm |
| 8, 8, 3, 1 | 20 | 8 | 8 | 0.2 µm |

Both histories give the same impulse because the time step and projected area are fixed. Repeat each pattern six times, then append identical clear ticks. All five event statistics, impulse and peak still agree. The two depths are now 0.6 and 1.2 µm. Against a zero-depth control they give opposite decisions at the pilot's strict 1 µm reporting threshold.

## Sharp bounds for this discrete model

Let n be the number of loaded ticks, S the pressure sum in integer units, P the attained peak and h(q) = max(q − T, 0) for integer T ≥ 0. Each loaded tick has integer pressure between 1 and P. Unloaded ticks contribute zero. Reserve one tick at P. For n ≥ 1 the summaries are feasible exactly when P ≥ 1 and P + n − 1 ≤ S ≤ nP. With zero ticks the only feasible sum and peak are zero.

* For the minimum, spread S − P as evenly as possible over the remaining n − 1 ticks, using adjacent integers if needed.
* For the maximum, start those ticks at one and fill them one at a time to P until no units remain.

The one-unit increment of h never decreases. Moving one unit from a larger value to a smaller one when they differ by at least two cannot increase the sum of h. Repeating yields the balanced minimum. Moving a unit from the smaller of two interior values to the larger cannot decrease the sum. Repeating leaves at most one interior value, giving the maximum. The reserved peak stays fixed throughout. With one tick or P = 1 the sequence is already determined. Multiplication by a positive coefficient and clipping at the cap preserve the extrema.

For exact final depth in this model one can instead sum h at the encoder and add those sums across windows. This works because all increments are nonnegative and no other operation changes the height. It cannot reconstruct intermediate heights or how a changed surface would affect later contact forces.

Run `python contact/test_pressure_bounds.py` to compare [the formulas](pressure_bounds.py) with enumeration for one to seven loaded ticks, pressures 1 through 9 and thresholds 0 through 10. These are algebraic fixtures. Their dynamic feasibility under a particular solver is unknown. No measured pressure has been rounded into this model.

When a prescribed recovery step can also reduce the depth, [order can matter even at fixed total change](RecoveryWindow.md).
