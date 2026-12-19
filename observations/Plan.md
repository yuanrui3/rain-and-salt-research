# Does a preview change the state that survives a skip?

This is an exploratory check on the same 512 synthetic training pairs used by the [update study](../transition/README.md). We already know that [subdividing every weather block](../subdivision/README.md) changes errors on these data. We fixed these three checks before computing the following new outcomes. No new fit choices, weather samples, development cases or test groups.

## Common start and reference

Use the published fit procedure once. For each weather order take its own ten-second state immediately before the common block. Reuse that start for all schedules and models. Within each pair the common forcing and duration must be identical. Report eligible pair counts. Fix the endpoint reference to the ten-second replay from each start. Report thickness contrast errors again against a two-second replay of this block alone. Check both branches of the first and last eligible pair of each included duration with the separate [scalar implementation](../integration/audit.py) to absolute tolerance 1e−10. Never substitute schedule-specific labels.

## Main comparison with equal update counts

Include all pairs with a common duration D of 24, 32, 40, 48 or 56 minutes. Observe the same unchanged forcing at minute 8 or minute D − 8, then request the endpoint at D. Each policy makes two state calls. Each coarse call fits in a single hourly step. Each learned call also applies one correction. All durations belong to the original eight-minute grid. There is no claim of equal wall time.

- Read-only preview. Evaluate the intermediate time from the starting state, discard the preview and evaluate the endpoint from that same start for duration D.
- Commit preview. Use the preview state as the start for the remaining duration. Early and late commits use the same two step lengths in opposite order. Neither policy receives additional data.

Check that each policy gives the same preview at the same time. Require the read-only endpoint to match a direct call and the continuous solution to agree across schedules within 1e−12. Use the existing coarse solver, learned correction and continuous solution. Compare early versus late endpoints within each policy. Primary outcome is RMS change of the signed wet-first minus dry-first thickness contrast across request times. Also report RMS change of branch thickness and mean absolute error of endpoint and signed contrast at each schedule. No drift alone can establish accuracy.

Report mean errors in the signed roughness and shading normal responses, and RMS change in these responses across request times. Use the [same material interface](../shelter/check.py), shared ten-second reference gate for each branch, packed frost, 16 fixed UV centres and phase 100. The constructed analytic surface is the target and the neural material is frozen. Sum squared normal components before averaging over sites and pairs. Count pairs with two, one or no active gates and keep all sites. Count branch frost bytes that change under closed gates.

## Separate duration checks

1. Restrict to 64 and 128 minute common blocks. Only these two of 18 possible ordinary durations remain on the eight-minute grid under eight equal subdivisions. Seven fall below the eight-minute minimum and nine remain above it off the grid. The 184-minute washout is separate. Compare one versus eight calls for each duration and pooled. This changes work. Report pair count, RMS change of thickness contrast and MAE against each fixed reference for all three methods. Check the result with an expanded weather sequence. This restriction cannot match the distribution of intermediate states.
2. On all 1,024 common-block starts independently set duration to 0, 0.001, 1 and 60 seconds without changing any forcing. Report mean and maximum absolute change in returned heat and rime from the start for each model. Report the same distances between learned and coarse outputs. Require exact zero-duration identity. Positive times are outside duration support. Finite observations cannot establish a mathematical limit or explain any particular long rollout.

Keep failed checks, exact ties and zero responses. These diagnostic controls neither establish causal effects of a real camera nor evaluate player interventions or new training objectives.
