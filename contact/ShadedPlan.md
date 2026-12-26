# Does a rounded roughness observation need more than 15 bits of update history?

Freeze this retrospective diagnostic before running it on the published calibration. It combines an invented state transition with existing decoder tables. It measures exact fixed-width label requirements for a single site and all possible starting pairs. It does not measure visual quality, file size, or a distribution of weather events.

## Inputs

Use [the same 16 sites and three full-coverage roughness tables](../scope/MaterialBoundPlan.md) via [decode](../scope/material_bound.py), including its independent shader checks. Hold phase 100, material and site fixed. Let the integer state range from 0 to 255 inclusive, using every input k/255. For output precision b = 8 and 12, multiply each decoded binary64 value treated as an exact rational by 2^b − 1 and round half up. Require all inputs to the rounding operation to be finite and in range before scaling. Cross-check with integer numerator and denominator arithmetic. Do not round the contrast itself.

## Decision

Use the [adjacent differences count](ShadedWindow.md) for every method, site and precision. Verify direct word counts against the independent earlier-prefix calculation, require counts between 1 and 5,559,681 inclusive and stop on any disagreement. Check every corresponding state-only count is 32,641 by the identity table. Report minimum, median and maximum label counts, the histogram of fixed-width bit lengths and the count requiring more than 15 bits per method and precision. Average the middle two counts for an even sample. Compute bits as the bit length of count minus one, meaning (count − 1).bit_length().

The primary criterion requires more than 15 bits at a strict majority of the 16 neural sites with eight-bit output. Preserve failures. Report the analytic and rounded base controls and the twelve-bit sensitivity separately. The rounded base may have flat steps and need not behave like an exact affine ramp. Do not generalize from one site to a record supporting multiple sites, to normal vectors or to state-dependent loading.

As a precision diagnostic count the entries within 10⁻¹² of any half-step boundary in normalized roughness for each decoder and precision, including exact ties. Check the count independently with integer arithmetic. Agreement of floating outputs within the shader check tolerance need not imply identical rounded codes near such boundaries. The primary calculation uses the original evaluator throughout. The diagnostic does not exclude or replace any entry.
