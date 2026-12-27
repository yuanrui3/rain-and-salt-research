# Does a time skip inherit more error than it creates?

The [timing study](../penalties/Plan.md) supplied each history's reference state at the start of the common weather interval. A game save can already contain error at that point. If we could correct either the past weather calculation or the skipped interval, which correction would reduce the final error more? We know the earlier thickness and shading results. This is a new diagnostic on the same synthetic training histories. It tests a numerical mechanism without fitting anything or opening new data.

## Four replays, one target

Use [the original generator](../transition/rollout.py) with train only. Keep exactly the 164 pairs selected by the timing study, in generator order. Check duration counts 38, 33, 43, 25, 25 for 24 through 56 minutes in eight-minute increments. Within each pair verify identical initial states, first event and fourth event, and the exact reversal of events two and three. The wet event comes first in the first branch. Stop at the end of event four. Never replay the final thaw.

The prefix comprises the first three events, including the common initial event. Its error includes the preparation of both histories. The suffix is event four, with the intermediate update either eight minutes after the start or eight minutes before the end. Preserve the branch states separately and pass both heat and rime across the boundary. Both histories use the same schedule. No observation, rounding of saved state or assimilation at the boundary.

Use the released [cell solver](../transition/cell.py). Primary fine step F is ten seconds. Primary coarse step C is at most 3,600 seconds per event or subinterval. Recompute from the original initial state for every setting. A letter in first position selects the prefix and one in second position selects the suffix.

| Path | Interpretation |
|---|---|
| FF | Reference throughout |
| CF | Only the prefix uses coarse updates. Its error propagates through a fine skip. |
| FC | Only the skip uses coarse updates. This reproduces the original reference start. |
| CC | Both stages use coarse updates. |

Compute the target by running FF with an unsplit suffix. Verify split FF agrees with it. Repeat the entire comparison using two seconds for F, then the continuous solution for F, including the prefix each time. Separately repeat the ten-second comparison using 60 seconds for C. This last control aligns all boundaries. It can produce zero schedule drift with nonzero error. No pooling of settings.

## Outputs and paired losses

Report mean absolute branch error and mean absolute contrast error in thickness (mm) and rime at the boundary for C versus F. At the final instant use thickness, rime, continuous frost, nearest-byte frost divided by 255, roughness and unit shading normal. Apply [the same neural material](../shelter/check.py) to every path including the target, using the packed frost, detail seed 100 and all 16 registered coordinates. For each history, fix the cover gate throughout the comparison to smoothstep((target cover byte / 255 − 0.04) / 0.90). Retain closed sites. Report how many pairs have zero, one or two positive gates. Verify that closing a gate returns the base material. The target therefore isolates propagation through a fixed decoder. It differs from the analytic shading target of the timing study.

For each setting, path, output and schedule, take the signed wet-first minus dry-first difference before measuring error. Use absolute value for scalars and Euclidean length for normals. Report mean error in the contrast against the matching unsplit FF contrast, alongside mean error of individual branches against FF. Average sites equally within each pair, then pairs equally. Also report RMS of late minus early contrasts, averaging squared lengths over pairs and sites before taking the root. Report how many pairs favor CF, favor FC or tie in site-averaged contrast error for each schedule. All equalities for interpreting scores use a 10⁻⁹ absolute margin in the output's units. Retain tiny and zero contrasts.

## Decision and cancellation

The primary loss L is mean thickness contrast error, equally averaged over the two schedules. Fixing the prefix saves L(CC) − L(FC). Fixing the suffix saves L(CC) − L(CF). Report both signed savings even when negative. Call the prefix the better repair only if it strictly saves error and strictly beats the suffix repair under all three fine references with hourly coarse steps. Apply the symmetric rule to the suffix. Otherwise report no robust winner. Report each schedule separately even when they disagree. Other outputs and the 60-second control are diagnostic. This compares stages of unequal duration and cost. It cannot establish which repair is faster or which physical process matters more in nature.

For each output and schedule let Y be the signed contrast. Subtract the unsplit reference from CF and FC to obtain vectors P and S. Put I = Y(CC) − Y(reference) − P − S. Report the mean squared lengths of P, S and I and twice the three mean inner products. Their sum must reconstruct the mean squared CC error. A negative cross term can mask errors. Never add absolute errors as independent contributions or use this squared decomposition to change the primary decision.

## Checks before interpreting

* Use the [independent scalar integrator](../integration/audit.py) on both orders of the first and last selected pair of each duration at two seconds. Check every prefix boundary and the unsplit final state to 10⁻¹⁰ absolute. Also verify the two-second suffix starting from the coarse prefix on those branches.
* Check split FF state agreement and continuous and 60-second aligned schedule agreement for the corresponding suffix solver to 10⁻¹⁰ absolute. Check the actual packed bytes separately. Stop on a discrepancy and report the stage and branch before any protocol revision.
* Under the original ten-second reference, reproduce the archived coarse and aligned 60-second thickness endpoint and contrast means for FC on both schedules to 10⁻⁹ using [the printed rows](../penalties/weather.txt). Do not compare analytic target errors with neural target errors.
* Independently reconstruct the signed terms and reductions with scalar loops. Require agreement at 10⁻¹¹ absolute plus 10⁻⁹ relative. Exercise zero error, opposing errors, interaction alone, order reversal, site averaging, vector norms, exact ties, negative savings and reference disagreement on invented arrays before reading study output. Record failures. No claims about player contact, forecast skill, images or real ice.
