# A clear plate can still carry water

A defrost action can remove visible frost and leave liquid that contributes to the next frost layer. Can the mass at the end of a second cycle tell us how much new frost accumulated?

## A conditional check on published measurements

[Rahman (2013), Tables 2.1 and 4.2 and §§4.2, 4.3.2](https://www.ideals.illinois.edu/items/45554/bitstreams/134940/data.pdf) describes two two-hour frosting cycles separated by about twelve minutes of passive defrost. We use both flat brass baselines from the natural convection experiment. We exclude the grooved geometries from this illustration. This is a retrospective calculation on published summary values.

Normalize all masses to the first cycle's end mass. Let R be the ratio of the second frost mass to the first and D the fraction drained at the first defrost. Suppose the second measurement includes all refrozen carryover. If no other water enters or leaves during defrost, the mass carried forward is 1 − D. With the same net addition as the first cycle, the next endpoint would be 2 − D.

| Flat surface | Second endpoint excess R − 1 | Undrained fraction 1 − D | Residual R + D − 2 | Display sensitivity |
|---|---:|---:|---:|---:|
| Polished | 23% | 22% | 1% | 0 to 2% |
| Raw | 19% | 17% | 2% | 1 to 3% |

All percentages use the first mass as denominator. Display sensitivity varies both printed ratios independently by half a unit in their last decimal place. These are arithmetic envelopes only. They omit balance uncertainty, common denominators, evaporation and variation across cycles. The reported inter-method agreement in §4.2 supplies no joint error bound for these ratios.

## What remains unknown

Write carried mass as 1 − D + e, where e is net exchange during the melt interval outside the measured drainage. The net addition over the following cold interval is then 1 + (R + D − 2) − e. Choosing e equal to zero or to the residual yields identical endpoints and drainage but different additions. This ambiguity concerns the two ratios alone. The source describes additional weighing. If the second reading were tared after melting to exclude carried water, the subtraction above would be inappropriate. The calculation neither proves a change in deposition nor attributes a fraction of the measured effect to refreezing.

[Rahman and Jacobi (2014)](https://doi.org/10.1016/j.applthermaleng.2013.11.062) also report differences in density between initial and later cycles on brass. These related reports cannot count as independent replications. Mass alone cannot specify thickness, much less an attached shading normal. No brass parameter is transferred to glass.

For a controlled follow-up, weigh each substrate dry, immediately after melt and after a matched cold interval on the **same tare**. Measure drainage independently. Add a handled, drained control alongside retained-water specimens. Record temperature and humidity, hold the cooling schedule fixed, and measure height and registered appearance separately. Keep the signed effects on retained mass and subsequent net addition separate. A prediction that gets the endpoint right by cancelling opposite errors should fail the component checks.

Run `python interaction/carryover.py` for [exact fractions](carryover.txt). The check reconstructs each bound from a second mass ledger and verifies both possible balances. A [planned instrument test](Balance.md) asks how sequential readout can bias a four-branch comparison.
