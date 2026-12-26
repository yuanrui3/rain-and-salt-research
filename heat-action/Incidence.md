# Can one restored action contrast be optimal for every material lookup?

Suppose we have selected a heat to replay. Within its record we know the possible pairs of canonical symbols at the same observation time without and with the action, with their probabilities. Each possible replay must use a pair attainable from one heat. Include every attainable pair in the list, even one occurring only on a probability-zero boundary. Can the selected heat minimize the expected squared error of the **difference** for every material that assigns one scalar roughness or one unit normal to each symbol at a fixed site?

Here is an exact test on this finite alphabet. It is separate from the [partition experiment](Plan.md). We neither run the test on pond data nor assume a trained network can realize every lookup.

## Criterion

Use one coordinate per symbol. For a pair (a,b) let r = eᵦ − eₐ, where e denotes a standard basis vector. The contrast under a common scalar lookup f is r·f. Let μ be the probability-weighted mean of all rows. Let r₀ be the chosen row and d = μ − r₀.

The chosen row is optimal for **every** scalar lookup in [0,1] precisely when for each nonzero difference v = r − r₀ there is a scalar λ ≤ 1/2 such that d = λv. Ties count as optimal. Equivalently, either the chosen row equals the mean, or the rows are collinear and the chosen row is nearest to the mean. The same criterion holds for all unit normal lookups with squared Euclidean error between the two contrast vectors. The contrast itself is never normalized.

## Proof and witness

Expand the expected loss for the alternative and subtract the chosen loss. The common second moment cancels, leaving

    (v·f)² − 2(v·f)(d·f).

If d = λv this is nonnegative for every f exactly when λ ≤ 1/2. If λ is larger, use f = v. When v and d are independent, solve the two equations v·f = d·f = 1 in their span. The loss difference is then −1. Affinely mapping the witness coordinates to [0,1] preserves the sign because every row sums to zero and both terms are quadratic. These constructions use the same lookup for both runs.

For normals, sufficiency follows by adding the three component losses. For necessity use a scalar witness and assign symbol i the unit vector

    (2t fᵢ, 0, 1 − t² fᵢ²) / (1 + t² fᵢ²).

Divide the normal loss difference by 4t². As positive t tends to zero the first component gives the scalar difference while the last component contributes a term tending to zero. Thus a strict reversal persists for sufficiently small t. For rational inputs the [witness routine](incidence.py) halves a rational t until the reversal is verified exactly. Failure of universality need not imply a visible error under any specific network.

## Three cases

* Two distinct rows reduce to the majority decision. Repeating the same row on separated heat intervals still counts its total probability.
* Pairs (a,a), (a,b), (b,b) give rows 0, eᵦ−eₐ, 0. At probabilities 0.45, 0.10, 0.45 the central pair loses for any scalar lookup separating the symbols. At probabilities 0.20, 0.60, 0.20 the central pair is universally optimal despite two changes.
* Give equal weight to (a,b), (b,c), (c,a) and (a,a). The first three rows sum to zero. The last row is optimal for all lookups even though the rows are not collinear.

For a check at several sites the criterion suffices at each site separately, so any fixed nonnegative weighted sum also works. This conclusion assumes each response depends only on the stated symbol at that site. Extra hidden inputs can invalidate it. A failed test exhibits a lookup that prefers another replay, without deciding which replay is best for the fitted material.

## Why checking every binary lookup can still fail

Suppose the possible pairs are (a,a), (a,b), (a,c) with probabilities 3/5, 1/5, 1/5. The first pair has a strict majority. Every binary scalar lookup makes its zero contrast optimal. All nonzero outputs have the same sign and the same magnitude, and their combined probability cannot exceed 2/5.

Now assign scalar values 0, 1/4 and 1 to a, b and c. The mean contrast is 1/4, attained by the second pair. Choosing the first pair costs 17/80 in expected squared error. Choosing the second costs 3/20. Unit normals can reverse this decision too. Assign (0,0,1), (8/17,0,15/17) and (1,0,0). The same comparison is 38/85 against 6/17.

A test that records only which replay wins each binary trial loses information. The matrix check below uses the **magnitudes** of the losses on those probes to test arbitrary scalar values.

## A sparse test using only symbol pairs

A table with a large alphabet need never form the vectors. Collapse all equal-symbol pairs to a single zero row and retain each distinct directed unequal pair. Count even attainable alternatives with zero probability. Their mass contributes nothing to the mean but the decoder can still choose them.

Every nonzero row has norm √2. A line intersects that sphere in at most two points. Three or more distinct collinear rows therefore have to be exactly zero and two opposite directions. Also, if the mean equals a nonzero row, all probability must be on that row. This follows from strict convexity of the squared norm, or by taking the dot product with that row.

These facts give the following test.

* For at most two distinct rows, the chosen row needs at least half the mass.
* For zero and two opposite directions, assign coordinates 0, 1 and −1. Choose any row nearest to the probability-weighted mean coordinate.
* Otherwise the selected row must equal the mean. For a nonzero row this requires mass one. For a zero row, every symbol must have equal total incoming and outgoing probability. Count each ordered pair as an edge with its probability as weight.

The [sparse routine](incidence.py) requires an expected linear number of dictionary operations in the number of listed pairs. It ignores the sizes of the symbol identifiers apart from hashing and equality. The bit cost of exact probability arithmetic is separate. The [tests](test_incidence.py) check the sparse rule and the witness construction against direct loss comparisons on scalar coordinate probes. The loss difference is a product of two linear forms, so its symmetric matrix has rank at most two. All larger principal minors vanish. Testing the diagonal and two-coordinate principal minors is therefore enough to verify positive semidefiniteness.
