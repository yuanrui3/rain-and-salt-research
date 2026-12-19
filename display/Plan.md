# Can a preceding light reverse the material ranking?

## Question and prior work

A fair-looking comparison can apply the same temporal filter to the reference and both candidates. Does the winner still describe the instantaneous material? Test one registered site under two assigned surface histories. Keep pose, geometry, exposure, coverage, material and current light fixed while changing only the preceding light. Use no learned weights, hidden evaluation groups, camera data or engine captures.

[Schied, Peters and Dachsbacher](https://momentsingraphics.de/HPG2018.html) estimate temporal changes to discard stale history. [Yang, Liu and Salvi](https://doi.org/10.1111/cgf.14018) discuss accumulation and history validation. We deliberately isolate one common linear blend, with no adaptive rejection, reprojection error, jitter, tone curve or clipping. The test concerns interpretation of a score. It proposes no new filter.

## Inputs fixed before comparison

Use the [earlier artificial lobe](../relighting/Plan.md) at view v = (0,0,1). For each of two histories take the corresponding sign in n = (0,±7/25,24/25). For light L write

    q = (n · (v + L))² / (2 + 2 Lz)
    I = (p + 2) (n · L) q^(p/2) / 8.

The reference uses these two normals with p = 2. Candidate N flattens both normals to v and retains p = 2. Candidate W preserves the two normals and uses p = 4. This exponent is an artificial width parameter. Verify positive dot products, unit directions and intensities strictly between zero and one. Hold all three materials fixed across frames.

In order use (horizontal magnitude, elevation component) = (12/13,5/13), (4/5,3/5), (3/5,4/5). At each elevation use azimuths +x, +y and −y in that order. Cross all nine current lights with all nine predecessors, current outermost. Each sequence begins afresh. The preceding frame has no earlier history. Use rational arithmetic.

## Primary score and controls

For each history and renderer blend the current intensity with weight 1−w and its own previous intensity with weight w. Compare the two candidates with the identically processed reference by mean absolute error across the two histories. Report the signed gap D = MAE(N) − MAE(W). Positive favors W. A reversal requires opposite strict signs between D(0) and D(w). Count ties separately. Never convert a tie into a win.

- For w in {0, 1/4, 1/2, 3/4}, report both win counts, ties and strict reversals over 81 ordered cases. Report the number of current lights admitting both strict winners as the predecessor varies at each weight.
- Include a control replacing every preceding frame by the same black field. Then D(w) must equal (1−w)D(0). Repeating the current light must give D(0) exactly. As another control, a candidate identical to the reference must have zero error for every sequence.
- Show the first strict reversal in the declared weight and case order with its two raw errors and two filtered errors. Report explicitly if absent.

## Continuous sensitivity

For every case locate all open intervals in 0 < w < 1 with a strict reversal. Split at the zeros of each affine signed residual for N and W, then at zeros of D within those pieces. Use exact interior signs. Report the case count admitting a reversal, its subset with the same strict raw winner at both lights, and the smallest lower endpoint with the first attaining case in declared order. This endpoint is an infimum, never a claim of a strict reversal at a tie. Check every piece independently by expressing the two-history MAE as the maximum of the absolute mean residual and the absolute half difference. Verify all sampled decisions against the continuous partition.

Reject failed identities or disagreement between the two calculations. If no strict reversal occurs, limit the negative result to this design. A reversal with the same raw winner at both lights specifically rules out explaining all reversals by a switch in which light favors each model. Distinguish that stronger test from any reversal. Counts are properties of the finite fixture. They estimate neither a field frequency nor an engine setting. Do not tune a history weight, claim learned performance or alter any frozen comparison.
