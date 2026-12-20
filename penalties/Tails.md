# Does the drift comparison depend on emphasizing the largest changes?

## Scope set before calculating the new summaries

The [original pooled results](README.md), [pair counts](Concentration.md) and [deletion checks](../deletion/Results.md) are known. Lower thickness drift coincided with higher material drift in the pooled RMS comparison. The pattern was uncommon at the pair level. A reader might give each storm equal weight by averaging its drift magnitude directly, without first squaring it. We ask whether changing how the pairs are aggregated can reverse either comparison.

Use only the existing 164 synthetic training pairs and their original cross-fitted predictions. Replay the [fixed comparison](influence.py) without tuning or changing any training rows, model, threshold, schedule, mask, precision, site or fold. Keep every pair, including zero responses. This is a retrospective sensitivity analysis. It cannot change the primary endpoint or establish performance on unseen storms.

## Quantity and decisions

For each pair use the original RMS across sites of the schedule change in the signed weather response. Keep vector lengths for normals. For thickness there is one scalar per pair. Analyze thickness and four material channels separately, retaining roughness and normals with both eight-bit and continuous frost. Let H and L be the 164 nonnegative magnitudes under the higher and lower interaction weights. Smaller is steadier. The comparison measures changes across schedules. Accuracy against a reference is a separate question.

For each k from 1 through 164 compute the mean of the k largest H values minus the mean of the k largest L values. Sort the two arrays independently. The worst cases may be different storms. Report the entire sequence for every channel. Include k = 1 (maximum), k = 164 (arithmetic mean), the original pooled RMS gap, both extrema of the sequence and the smallest k attaining each extremum. Count gaps greater than 1e−9, gaps below −1e−9, exact zeros and other gaps within tolerance separately. Use the same tolerance for the pooled sign and the mean reversal decision. Report any case in which the mean reverses the pooled RMS direction.

The primary question is whether each pooled direction holds for **every nondecreasing convex loss** applied to these magnitudes and averaged across the same pairs. A gap in the opposite direction larger than 1e−9 contradicts that ordering. If so, give the strongest opposite gap and an explicit loss witnessing the reversal. For a claim about the exact stored numbers require the weak inequalities for all k without tolerance. If the only violations are within tolerance, call the empirical direction unresolved. Do not interpret a horizontal tolerance as a bound on output error for losses of arbitrary slope.

## Why these summaries suffice

The equivalence is the standard [weak majorization criterion, Theorem 6.3](https://math.bme.hu/~petz/matrixPD.pdf#page=235). Write Sₖ(x) for the sum of the k largest values, allowing S₀ = 0. For threshold t define the total excess Eₜ(x) = Σ max(xᵢ − t, 0). Then

    Eₜ(x) = maxₖ [Sₖ(x) − k t].

Thus Sₖ(H) ≤ Sₖ(L) for all k implies that every excess is no larger under H. Over finitely many values any nondecreasing convex loss agrees with its piecewise linear interpolant. That interpolant is a constant plus a nonnegative linear term and nonnegative multiples of these excess losses. This proves the ordering for all such losses.

Conversely, if Sₖ(H) exceeds Sₖ(L), choose t equal to the kth largest value of L. Then Eₜ(L) = Sₖ(L) − k t while Eₜ(H) ≥ Sₖ(H) − k t. This gives an explicit reversal even with ties. Exchange H and L for the opposite claim. Use total excess divided by 164 for the reported witness. A threshold chosen to demonstrate failure is a mathematical example, never a calibrated perceptual threshold.

## Independent checks

1. Verify the criterion on invented rational vectors, including ties, permutations, zeros and crossings. Check every prefix against a separate excess calculation at every observed breakpoint.
2. For the existing comparison verify the original aggregate RMS and all 820 fixed-fit omissions against [the archived rows](../deletion/scores.txt), to absolute tolerance 1e−12 for RMS. Never substitute the refitted deletion columns. Check pair labels against [the original counts](influence.txt).
3. Use exact rational sums of the binary floating-point magnitudes for sign and tie decisions after the square root. Independently check counts, witness thresholds and mean excess from unsorted samples. Withhold interpretation on any discrepancy. Check the prefix implementation on invented inputs with [test_tails.py](test_tails.py). The [comparison routine](tails.py) reports a witness for either sign even when its numerical size is below tolerance. Keep unresolved cases labelled as such.

No new weather group, physical solver, learned objective or material is introduced. The result describes these finite distributions. It says nothing about which risk preference a player has or how visible a change is.
