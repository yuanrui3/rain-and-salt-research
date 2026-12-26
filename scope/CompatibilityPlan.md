# Can one shift account for both late frost codes?

The [calibration experiment](OffsetResults.md) puts the same offset on two histories. Here we test whether that assumption is even compatible with the late codes of the [published pond comparison](../penalties/Path.md), conditional on the two continuous early inputs. This retrospective feasibility check cannot identify a physical cause.

## Inputs and decision

Use the original 164 pairs in order with frozen folds and the lower (main) and higher (both) interaction weights. Reproduce the [existing trace](../penalties/influence.py) and [material stages](../penalties/stages.py) unchanged. For each record use early wet, early dry, late wet and late dry frost before coverage. Multiply each continuous binary64 input by 255 in binary64, then treat the result as an exact rational. Require half-up rounding to agree with every recorded byte. Verify 57 and 67 changed history codes and total squared contrast drift 23 and 34 respectively against [the published totals](../penalties/counts.txt). Stop on disagreement.

For each pair subtract dry-first from wet-first at each schedule, then subtract the early contrast from the late one. Count a pair as changed if either history changes code. For example, equal nonzero code increments in both histories count as two changed history codes and one changed pair with zero contrast drift.

The primary question is whether a strict majority of pairs with nonzero byte contrast drift under the higher weight admit one shared offset per pair. A tie misses and an empty denominator leaves it unresolved. Report both weights separately. For each report total, any code change, nonzero contrast drift and their compatible counts. Also report the squared drift contributed by compatible pairs and zero-based pair 30's compatibility and squared drift. As a sensitivity check reverse early and late and repeat the counts and energies, keeping the forward decision primary. Never pool directions or treat pairs as independent samples.

## Exact feasibility

For each history shift its early input x by the same δ in byte units, clip to [0,216.75] and round half up. For target k in 0 through 217 the admissible offsets form the interval [k−1/2−x,k+1/2−x). Remove the lower bound at k = 0 and the upper at k = 217. The two intervals must overlap. Equality of a lower and an excluded upper endpoint fails. No fitted tolerance. Independently try −217 and each finite lower endpoint in [−217,217] through the clipped forward map. A feasible offset outside the search range saturates both inputs and has an equivalent endpoint inside it. Check exchange of histories and exact threshold ties on invented records before scoring. Stop on disagreement.

Feasibility allows arbitrary common input shifts within a pair. It does not establish that the actual continuous shifts matched, that a dynamical solver could produce the alternative inputs or that the same shift works across pairs. Incompatibility rules out that specific explanation only for the observed codes and chosen starting precision.

Run `python scope/test_compatibility.py` for the [interval check](compatibility.py). On the invented quarter-code inputs all threshold events fall on the quarter grid. Exhaustive search of that grid covers every attainable target pair.
