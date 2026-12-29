# Reconstructing a weight from the weather replay

A saved interval tells us which two histories to blend. Can a renderer recover the blend weight without keeping a weight table? On the [sampled partition](../endpoint-replay/README.md) there is a direct trade between shared storage and additional evaluations. This argument assumes a deterministic replay at rational interior heats, with the same coordinate, forecast and material conventions as the original endpoint calculation.

## One coordinate

Normalize a heat interval to [0,1]. Its two endpoints have distinct symbols A and B. The partition guarantees exactly one change, from A to B. Write p for the position of that change. A uniform initial heat selects A with probability p. For b bits let S = 2ᵇ − 1. The [finite weight](../return-risk/Plan.md) assigns integer code

    c = floor(S p + 1/2).

Place S probes at (j + 1/2) / S for j from 0 through S − 1. Exactly c probes lie at or below p. With equality assigned to A, the observed sequence contains c copies of A followed by S − c copies of B. This is just a count of equally spaced midpoints. The equality convention matters. If the simulator assigns a tie to B, the count is one lower at a midpoint tie. A guarantee that excludes ties also suffices.

Find the first B by binary search, including the possibility that all probes give A. There are 2ᵇ possible counts. Each comparison at probe j tests whether c exceeds j. Halving the candidate set gives the exact count in b probes. A deterministic algorithm seeing only A or B needs at least b comparisons in the worst case, since a shallower binary tree has fewer than 2ᵇ leaves. This limit does not apply to a simulator that exposes continuous fields, derivatives or a formula for its transition.

As an example, four bits give fifteen positions. If p = 0.7, probe indices 0 through 10 select A, including the exact tie at 10. Search tests indices 7, 11, 9, 10 and returns 11. An equality assigned to B would return 10.

## Sharing evaluations

For one interval and one forecast, many observation times may differ between the two endpoints. Each can follow a different branch of the same search tree. At depth d starting from zero, each occupied d-bit prefix of the counts needs one common heat. The number of distinct interior heats is therefore

    sum over d = 0,…,b−1 of the number of distinct floor(c / 2^(b−d)).

Each time with a change costs b individual symbol queries. For k such times the number of shared heat queries is at most the sum of min(k, 2ᵈ) over the same depths. This measure counts distinct initial conditions. How many time steps an engine must execute for each one depends on its dynamics and cache. The original two endpoint evaluations remain necessary for this method. When no symbols change there are no extra queries.

A single uniformly chosen probe also gives a coherent initial heat across forecasts and times. Its marginal probabilities equal the finite weights. Rendering one such history can have a larger error than blending and requires keeping the draw consistent. The weighted display can still disagree with every physically reachable history. In particular, taking the mean direction on the sphere and enforcing a peak cap are separate operations from sampling.

## Limits

The reconstruction exchanges a stored probability stream for queries. It retains the shared boundary table, simulator, forecast and temporary working memory. A third symbol at a queried point falsifies the premise. Passing the search alone cannot establish it. Two changes can be entirely invisible at all queried points. The [between-tick counterexample](../free-clock/README.md) makes the restriction to certified observation times important. This analysis does not cover an evolving forecast, continuous return times or another player action.

A [finite-grid check](Gap.md) gives the largest undetected count error and the probe cost of verifying a tolerance when one extra excursion is possible.

## What a shared draw preserves

Consider the joint vector of all changed symbols for one saved interval. Each coordinate changes once. Label its lower-heat side 1 and its upper-heat side 0, even when the original symbols differ from coordinate to coordinate. Write pᵢ for the true switch position and qᵢ = cᵢ / S for the rounded probability. Coordinates can share a switch.

Couple the two histories by drawing one uniform number U on [0,1) and comparing the true history at U with the replay at the midpoint of the bin containing U. Coordinate i differs exactly between pᵢ and qᵢ up to zero-mass boundaries. The expected number of unequal coordinates is therefore

    sum over i of |pᵢ − qᵢ|.

Every coupling with these marginals has at least this cost, since each coordinate must disagree with probability at least its absolute probability difference. The shared draw attains all the individual lower bounds together. This is a comparison of distributions. A player loading a save has no access to the discarded U. For an independent new draw, the per-coordinate disagreement is pᵢ(1−qᵢ) + (1−pᵢ)qᵢ. Subtracting the coupling lower bound gives

    2 min(pᵢ,qᵢ) (1 − max(pᵢ,qᵢ)).

For example, with one change at 1/2 and eight bits, q = 128/255. The optimal coupling mismatches with probability 1/510, while an independent reload mismatches with probability 1/2. A sampler can represent uncertainty well and still disagree often with the particular history the player experienced.

Small marginal error allows a large change in the distribution of the entire history. Sort the distinct switch positions and append the two boundaries. Each consecutive gap has one distinct symbol vector because crossing any switch changes at least one coordinate permanently. Its probability is the gap length. In the quantized law the corresponding mass is the difference of successive rounded probabilities, possibly zero. Total variation is half the sum of the absolute changes in these gap lengths.

For example, put switches on both sides of each probe, a distance 1/(1000 S) away. The union of the narrow gaps around the probes has probability 0.002 in the original law and 1 under replay. Thus the total variation distance is 0.998, even at eight bits where each coordinate probability changes by less than 0.002. Making the gaps narrower can drive this distance arbitrarily near one. This is a constructed stress case with an increasing number of coordinates as the width grows. It gives no estimate of the effect on the pond.
