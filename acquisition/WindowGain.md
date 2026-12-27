# Which exposure wins if the closing reference is uncertain?

With one gain shared across four reference images, all 11 strict preferences between 90 and 120 seconds survived even 1% uncertainty when scoring the weather interaction. With a gain per image, **all 11 could reverse at 0.1%**. Both the analytic and neural materials showed this pattern on the same synthetic grid.

This is a [retrospective check](WindowGainPlan.md) of the [published duration comparison](WindowResults.md). We ask how well two exposures estimate a single instant. We leave the distinct question of matching the average over each exposure unchanged.

## One reference for both choices

We keep the simulated exposures fixed. Each gain multiplies all 64 linear intensities in its assigned reference rows. Rows correspond to two weather histories under two update schedules. The interaction subtracts the difference between histories under one step from that under four steps. The pooled control keeps all four rows. Compute mean squared errors after this operation.

For each score let u and v be the nominal residuals at 90 and 120 seconds. Let t be the change to the reference after the same operation. The difference in errors is

    mean((v − t)² − (u − t)²) = mean(v² − u²) + 2 mean((u − v) t).

A negative result favours 120 seconds. For each gain group take the reference with other groups set to zero and apply the scoring operation to get its contribution r. Multiply the sum of absolute values of 2 mean((u − v) r) across groups by the gain tolerance. Adding and subtracting this radius gives the extremes, since each gain can move independently to either limit. See the [two-site derivation](../observability/GainBounds.md).

## How many strict preferences admit both directions?

Each entry counts cases out of 11 for **each** material. The remaining strict preferences survived. No case was unresolved. The twelfth pair, k = 3, started tied and admitted neither strict preference at the tested precision.

| Score and gain grouping | 0% | 0.01% | 0.1% | 1% |
|---|---:|---:|---:|---:|
| Interaction, one gain | 0 | 0 | 0 | 0 |
| Interaction, per history | 0 | 0 | 0 | 2 |
| Interaction, per schedule | 0 | 0 | 0 | 10 |
| Interaction, per image | 0 | 7 | 11 | 11 |
| Pooled, each of the four groupings | 0 | 3 | 7 | 11 |

At k = 10 the original closing-time comparison favoured 120 seconds. Here are the bounds at 0.1% for the interaction, in units of 10⁻⁹ mean squared intensity.

| Grouping | Analytic | Neural |
|---|---:|---:|
| One gain | −1.262 to −1.206 | −1.288 to −1.231 |
| Per history | −1.277 to −1.191 | −1.303 to −1.216 |
| Per schedule | −1.441 to −1.027 | −1.471 to −1.049 |
| Per image | −18.888 to 16.420 | −19.058 to 16.539 |

A common gain acts on the reference interaction itself. Separate gains can feed the brightness of an individual row into the difference. Retain the calibration grouping with the images. The intervals describe possible changes for each case separately. They do not imply a single calibration reverses all cases, or that any physical camera has these errors.

The [calculation](window_gain.py) checks the original RMS scores. A [second implementation](test_window_gain.py) reconstructs the fields using scalar shading and bisection, scores the gain corners directly and checks the tables. Both checks use the same published synthetic material parameters.

Requiring [one calibration across all durations](SharedWindow.md) limits simultaneous reversals at 0.1% to six of the 11 strict interaction rankings.
