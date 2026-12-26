# When weights alone destroy recovery

Suppose we save only the pooled endpoint and interaction losses E and I and later want the action loss A. The [quadratic criterion](PooledIdentification.md) tests one choice of weights. Here we ask whether **changing the weights** can change its verdict. Positive weights keep exactly the same observations. Repeated labels still require an identical signed error, including the reference.

For two records, there is exactly one mechanism. Both rows use the same two distinct nonzero action differences, up to order and sign, and the second row reverses exactly one sign. Then and only then does the verdict change. Recovery works only at equal weights. This concerns all possible lookups, without fixing a particular E or I.

## Size of the effect

Call the first pair of scalar differences x,y. Give its row weight p and the other row weight 1−p, where 0 < p < 1. Under the sign reversal,

    A = (x² + y²)/2
    I = p(x−y)² + (1−p)(x+y)².

For positive I the exact range, with E free, is

    1 / (4 max(p,1−p)) ≤ A/I ≤ 1 / (4 min(p,1−p)).

Indeed 2|xy| ≤ x²+y² with equality at x = ±y. All intermediate values occur by continuity. At weights 3:2 the interval is [5/12,5/8]. At equal weights it collapses to 1/2. Scaling makes the examples bounded. The pooled proof explains how an offset can also match endpoint losses between examples. These limits do not condition on a specified endpoint loss.

### Two roughness maps with identical saved scores

Take ABCD and ABDC with weights 3:2. Use the same target roughness 0.5 at every endpoint. The first row changes A to B and C to D. The second reverses the C to D change.

| Predicted roughness at A,B,C,D | E | I | Action loss |
| --- | ---: | ---: | ---: |
| 0.3, 0.8, 0.3, 0.8 | 0.065 | 0.4 | 0.25 |
| 0.4, 0.9, 0.8, 0.5 | 0.065 | 0.4 | 0.17 |

The first lookup gives interaction losses 0 and 1. The second gives 0.64 and 0.04. Their weighted means match despite different action errors. With equal weights the interactions would instead average to 0.5 and 0.34. All values here are invented.

For a fixed comparison, record the action loss directly. If weights may change later, retain the per-group sums of squared response errors and observation counts at the granularity that will be reweighted. A single aggregate generally loses this flexibility.

## Classification

Treat each action difference as an oriented edge between two labels, acting on a scalar error table by subtraction. Ignore loops when counting directions. An undirected edge specifies a direction. Distinct directions are linearly independent in pairs. In a two-dimensional span there are at most three directions. Two disjoint edges allow only those edges, and two adjacent edges allow at most the triangle on their three labels, as can be checked from their nonzero coordinates.

The action form has rank equal to the dimension of the edge span because all weights are positive. The interaction form has rank at most two, one squared contrast per row. Thus dimensions above two rule out proportionality. In dimension zero both vanish. In dimension one recovery works whenever any interaction survives. Neither case depends on the weights.

In dimension two, if each row uses at most one direction, each must supply a different one. The action and interaction coefficients must agree in ratio separately on the two directions. The weights cancel in these comparisons.

Suppose instead the first row uses two independent directions x,y. For proportionality A = cI we need c > 1/4 since A − I/4 averages squared half-sums and x+y is nonzero as a linear form. The first row's contribution before weighting is

    (x²+y²)/2 − c(x−y)².

Its matrix has determinant 1/4 − c, so a row using only one direction cannot cancel it. The second row must also have two independent directions. Its change of basis has determinant ±1 since at most one edge is replaced by the third side of a triangle, a signed sum of the first two edges. Its contribution has the same nonzero determinant. Cancellation therefore requires equal weights by taking determinants in dimension two.

The two rows share at least one direction. Set that difference to zero while keeping another nonzero. This forces c = 1/2. Each row's contribution now equals the product of its differences. Cancelling these products requires identical unordered directions and opposite product signs, by factoring out the common edge. This proves the claim. The same conclusions hold for vector errors by summing coordinatewise and embedding the scalar examples.

## Exhaustive check

There are four ways to identify one endpoint of the first edge with one of the second, plus the all-distinct case. For each there are two edge orders and two choices of sign to reverse. This gives 20 patterns up to relabeling.

An [independent computation](weight_intervals.py) enumerates all 4,140 partitions. For weights (1+t,1) it tests all two-by-two minors of the columns containing the coefficients of 2A and I. A single nonzero minor polynomial with coefficients of one sign excludes proportionality for every t > 0. Where every polynomial vanishes, the code separately checks for zero interaction. It repeats the check for the opposite ordering and at equality. A mixed-sign case without a certificate would stop the enumeration.

The [tests](test_weight_intervals.py) find 698 always recoverable patterns, 3,422 never recoverable and 20 recoverable only at equality. They verify the reversal description and loss bounds separately. This counts possibilities, not their prevalence. With more than two records, other cancellations can occur.

## Which designs survive any positive reweighting?

For any finite collection of rows with a fixed pattern of labels, the following test covers arbitrary positive record weights. It allows the recovery coefficient to depend on the known weights.

* If all action edges are loops, A vanishes.
* If all nonzero edges use one undirected pair, at least one row must have nonzero interaction as a form. Its positive weight then guarantees recovery.
* With two or more distinct directions, each row with a nonzero edge must either have exactly one nonzero edge (all rows of this type give A = I/2) or have opposite edges (all give A = I/4). The type must be the same across active rows.

To see necessity in the last case, suppose recovery works for every positive weighting. Every two-column minor of the flattened action and interaction matrices vanishes throughout the positive orthant. By continuity this holds on every one-row and two-row restriction. A row with nonzero interaction must therefore have proportional action, hence only one edge direction. The same-sign duplicate has zero interaction and cannot qualify as such a row. The other possibilities are the two types listed above.

A same-sign duplicate could coexist with a nonzero interaction row only on the same edge direction, by restricting to those two rows. There must be some nonzero interaction row, so allowing a duplicate would force the entire graph onto one direction. Finally any two rows on distinct directions must share a ratio, and a third row on a different direction enforces equality between ratios even on a common edge. Sufficiency follows by adding the identities.

For example, ABAB alone has zero interaction, yet adding ABBA guarantees recovery for every positive weighting on these two records. The extra record exposes the very same edge. Adding CDDC instead leaves an unobserved direction. The [implementation](weight_intervals.py) uses only label comparisons. It checks a guarantee over weights, not whether any particular weighted sum is recoverable. The latter requires the [pooled test](pooled_identification.py).
