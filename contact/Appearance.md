# When does recovering the hidden film improve a surface prediction?

The [two-zone experiment](ZoneResults.md) found different physical effects for identical observations. Even a large thickness difference could map to a tiny material change. Conversely, a model with the true depths could have enough material bias to lose the benefit. We know the physical separations and earlier single-history material fits. We specify this paired appearance comparison before computing its outcomes.

## Fixed examples and information

Keep all ten pair rows of [the published examples](zones.txt) in order. Two pairs repeat under different readings. Report all rows with their original roles and count distinct ordered pairs separately. No new search, reweighting or held-out histories. These examples were chosen using physical separation. They need not maximize appearance separation.

Reconstruct both film branches at each loss pair from the 8 s maps and the two rational losses in units of 1/256 mm. Require exact equality between histories of both wet-area maps and the row's named additional readings. Verify the recorded squared physical distance exactly. Two depths have no ambiguous witness. Check that adding those readings distinguishes each example.

For each history the target is the analytic material at the stamped sites minus the analytic material at the same sites without the stamp. Use all 221 positions, including clear sites, with the [original material](Plan.md) and seed 100. Score two fields separately, scalar roughness and the three-component normal. Keep signed differences before scoring. Use Euclidean length for each normal difference, without renormalizing the difference or dividing by the number of components.

## What can a shared prediction achieve?

Write A and B for the two target fields, M = (A+B)/2 and D = (A−B)/2. Use the square root of the mean of squared site lengths as the field norm. Give both histories equal weight. Any common answer C has squared joint RMS error

    (||C−A||² + ||C−B||²)/2 = ||D||² + ||C−M||².

Thus H = ||D|| is the smallest possible error even allowing a different oracle midpoint for each listed pair. It also bounds the worse of the two errors from below. This comparison assumes the same output from identical observations, with no extra history. M uses the targets. It need not be a realizable surface or a single rule across pairs.

## Two tests of access to state

Give the original frozen neural model, the table fitted once on the original training set and the original base model both exact branch maps in each history. Include zero signed effect as the action omission control. No changes to materials, fitting examples or weights. For predictions X and Y, put P = (X+Y)/2 and Q = (X−Y)/2. Report H and, for each method and channel, joint error E, midpoint bias b, difference error d and error F after collapsing both predictions to P.

    b = ||P−M||       d = ||Q−D||       E² = b² + d²       F² = b² + H²

The primary test is E < H. A win certifies a benefit over every common answer on that pair. A loss or tie leaves that claim unsupported. The secondary test E < F isolates benefit over suppressing this model's predicted variation while preserving its mean. This collapse also uses privileged information. Count wins, ties and losses separately for each test and channel, once per distinct pair. For either test require a gap greater than 1e−12 RMS for a strict decision. A single non-win defeats an all-pairs claim for that method and channel. If H is at most 1e−12, record no resolved separation in that channel.

## Checks and limits

Check scalar and vector analytic outputs at every site, unit normals, clear defaults and zero signed effect outside contact. Independently recompute errors by direct summation, including errors against both common midpoints. Require agreement within 1e−12 absolute. Check identical fields, opposite signed vectors, a swapped prediction, label reversal, vanishing predictions and exact prediction. Score the midpoint and zero controls even for a vanishing bound. For numerical controls only, extend the loss range beyond the study. Compare two dry histories (96, 192) and (97, 193). Then compare (96, 192−1/1024) with (96, 192−1/2048), using the same loss units. Require identical masks within each control pair and exactly zero error and separation for the dry pair. Keep both controls separate from the ten examples. Stop interpretation on any failed check.

All comparisons concern synthetic material parameters on one surface. They cannot establish perceptual visibility, frequency under weather, generalization or the ability to infer the missing depths. No p-values or pooled channel scores.
