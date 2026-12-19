# When does physical stability survive a material transform?

The [pond comparison](../PAPER.md) measures how a contrast changes when the same weather forcing is integrated on two schedules. A stable physical contrast can move after a deterministic transform, even before rounding. The reason is that both histories can move together across a region with changing slope.

## Zero drift

Write x and y for the early-schedule states in the two histories and x+b and y+a for the corresponding late states. The physical response is y−x on the first schedule. Its drift is d = a−b. At a fixed site, for the same material function f in all four cells, the output drift is

    D = f(y+a) − f(y) − f(x+b) + f(x).

A continuous map on a convex domain sends every zero-drift quadruple to zero drift **if and only if it is affine** on that domain. Sufficiency follows by substitution. For necessity, choose any segment with endpoints p,q. Take x=p, y=(p+q)/2 and a=b=(q−p)/2. The zero-drift condition requires the value at the midpoint to be the mean of the endpoint values. Bisect repeatedly and use continuity to extend the equality from dyadic fractions to the entire segment.

This statement concerns all admissible mathematical inputs. A physical solver might visit only a subset. A nonlinear map can preserve a particular contrast. Even an affine map can weight different state directions differently, so a smaller vector norm need not preserve a ranking across predictors.

## A quantitative bound

Suppose f is differentiable with Jacobian J bounded in operator norm by L, and J is K-Lipschitz over a convex region containing the states. Use Euclidean norms. Let q = y−x and qʹ = y+a−x−b. Then

    ‖D‖ ≤ L ‖d‖ + K min(‖a‖, ‖b‖) (‖q‖ + ‖qʹ‖)/2.

Integrate along the two schedule displacements. At t in [0,1] put u=y+ta and v=x+tb. The integrand is J(u)a − J(v)b. Splitting it as J(u)d + [J(u)−J(v)]b bounds its norm by L‖d‖ + K‖u−v‖‖b‖. Interchanging the roles of the two Jacobians replaces ‖b‖ by ‖a‖. Finally u−v = (1−t)q + tqʹ, so the integrated separation is at most the average endpoint separation.

If a=b, the first term vanishes but the second can remain. If a=b=0, any deterministic common map gives D=0. These are different guarantees. The second term can be attained for a scalar quadratic with equal shifts in an interval. An independent bound L(‖a‖+‖b‖) can be tighter when histories are far apart.

## Continuous pond input

Use dimensionless state (w,r) with w equal to nonnegative ice thickness divided by 1.6 mm and r the rime fraction in [0,1]. Before packing or masking the [implemented map](stages.py) is f = 0.85 r s(w), where s is the cubic 3w²−2w³ on [0,1] and one above it. A valid L is 0.85√(1 + 1.5²), since |s| ≤ 1 and |sʹ| ≤ 1.5.

A valid K is 5.1. Within the cubic interval the Hessian divided by 0.85 has diagonal entries r sʺ and 0, with both off-diagonal entries sʹ. Write z = |1−2w|. The absolute first diagonal is at most 6z and sʹ = 1.5(1−z²). Each absolute row sum is at most six because 6z + 1.5(1−z²) increases to six on [0,1]. Symmetry bounds the operator norm by the maximum absolute row sum. Above the interval the Hessian vanishes. The gradient agrees on both sides at one, so integrating on each piece gives the same global bound. The factor 5.1 cannot be decreased uniformly, as the derivative along w changes at a rate approaching 5.1 near zero with r=1.

The bound uses both state coordinates in the specified units. Thickness drift alone omits rime. Nearest-code rounding can add at most 2/255 to the absolute scalar drift by summing four half-code errors. A history-dependent mask or a moving coordinate changes the map and requires separate treatment. No saturation rate, network smoothness constant or empirical cause follows from this argument.
