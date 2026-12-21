# The same bytes can call for opposite decisions

A decoder receives two compressed histories and an exact flag for every vertical normal. Should it restore every flagged normal before computing the change between the histories? Restoration can only help or preserve the individual normals. **Even with both complete streams and both sets of flags, a decoder cannot always tell whether restoration improves the change.**

This claim concerns a choice between two displayed reconstructions under a particular codec. It does not restrict an encoder that sees the original fields, a different codec or a decoder given more information.

## What the decoder lacks

Let e be the decoded normal minus the original on the first branch and f the corresponding error on the second. The response is the second normal minus the first. When only the first original normal is vertical, setting its reconstruction to the pole lowers the mean squared endpoint error by ‖e‖²/2. The change in squared response error, corrected minus raw, is

> ‖f‖² − ‖f − e‖² = 2 e·f − ‖e‖².

The cross term can outweigh the saved error. If both flags are set, correction eliminates the entire local response error. If neither is set, the displayed values stay unchanged. A flag records a normal direction, not a physical diagnosis of whether a site is dry.

## Identical inputs to the decoder

Use the [two-site construction](VisitExample.md) with the four-record Commit rule. It uses the first two east coordinates in the border block of each map. A chart value x represents (−sin x, 0, cos x). The remaining coordinates are zero. Take h = 1/16, a = 7h and b = 3h/8 in radians.

Both branches start with (0, 0), (a, 0), (a, b). At the last visit the omission branch is (0, 0) and the action branch is (0, t), where 0 < t ≤ b. Only the last action input changes between examples.

The first three observations reconstruct exactly in ideal arithmetic. The final residual is (−a, −b) or (−a, t − b). The step is h and every second component has magnitude below h/2. Both final records therefore store the same peak a and digits (−7, 0), leaving (0, b) on both branches. None of this relies on rounding a tie. The action site has the same unset flag for all positive t. The two sets of flags differ **between branches**, but the entire pair of streams and flags is identical **between examples**.

Raw decoding gives zero response. Restoring the flagged first endpoint yields a response with angular displacement b. Only one site contributes to the response error. Its two Euclidean errors are

| Last action value | Raw | Corrected | Smaller error |
|---|---:|---:|---|
| b/4 | 2 sin(b/8) | 2 sin(3b/8) | Raw |
| b/2 | 2 sin(b/4) | 2 sin(b/4) | Tie |
| b | 2 sin(b/2) | 0 | Corrected |

In general the errors are 2 sin(t/2) and 2 sin((b − t)/2). Divide by √221 for full-field RMS. The sign reverses at b/2 while the endpoint benefit stays fixed. Any deterministic rule reading only these bytes must choose the same option in the first and last rows. Randomization cannot guarantee the best choice in both either.

## Scope and prior work

[Tyree et al., sections 3.2–3.4](https://doi.org/10.5194/gmd-19-11265-2026) describe corrections for preserving specific values and derived quantities in lossy compression. [Glasserman and Yao](https://doi.org/10.1287/mnsc.38.6.884) discuss how dependence affects the variance of differences in simulation. Here the two errors are deterministic vectors. The question is whether the *sign* of the correction's effect can be inferred after compression. We make no priority claim for masks, error cancellation or this type of indistinguishability argument.

Run `python hodge/test_pole_mask.py`. It checks all 221 bit positions and nine choices of scale and offset, including four positive t values per choice. It checks the emitted bytes exactly and the decoded chord lengths numerically. This example is constructed, with no estimate of its frequency or visibility. See the separate [measurement protocol](PolePlan.md).
