# What must an uncertain reading cost a smooth defrost forecast?

Two arrival readings can be different yet too close to support different predictions from a stable decoder. The [collision study](README.md) required equal codes. The [margin study](MarginPlan.md) required a code to survive perturbations unchanged. Here a prediction can vary with its input. We ask how accurately it can respond when the input is uncertain and its slope is limited.

## Information and loss

Reuse the first 512 synthetic training nights from the [two exports](../interaction/Plan.md), with the same identity and ordering checks. No additional histories. Each night supplies four cases in this order, wet first and cold first at 2 seconds, then wet first and cold first at 10 seconds. The target yᵢ is frost after 180 seconds of idling with automatic defrost minus frost after 180 seconds parked. Use the exact difference of the two exported binary64 endpoint numbers. The centre xᵢ of the input interval is the exported arrival frost.

Allow a separate scalar predictor g for each night. Within a night, give it only a reading z in Iᵢ = [xᵢ−r, xᵢ+r] intersected with [0,1]. It receives neither the order nor the numerical step. Require |g(x)−g(z)| ≤ L|x−z|. Constrain the response to [−1,1]. Minimize the mean over four cases of the largest absolute error on each case's own interval. The reading can be perturbed separately on each case. This is a best attainable descriptive fit with unrestricted knowledge of the four targets at design time. It is a lower bound on this loss for any single shared predictor with the same restrictions. It is not a forecast on unseen nights.

The primary setting is L = 1 and r = 1/512, a nonexpanding map and half a uniform eight-bit bin. Neither value is a sensor calibration. Secondary settings cross L in {0,1,8,64} with r in {0,1/512}. Keep all eight rows, including ties and unexpected signs. No binary labels are stored in the primary setting.

## Reduction to four error allowances

Write eᵢ ≥ 0 for an upper bound on the error over Iᵢ. For every pair let

    wᵢⱼ = max(0, |yᵢ−yⱼ| − L dist(Iᵢ,Iⱼ)).

The closest two points force eᵢ + eⱼ ≥ wᵢⱼ. Conversely, whenever all six inequalities hold, take the maximum of the four functions

    yᵢ − eᵢ − L dist(z,Iᵢ).

At z in Iⱼ the j term supplies the required lower bound and every term lies below yⱼ + eⱼ. The maximum is L-Lipschitz and clipping it to [−1,1] cannot increase any error. Thus minimizing the sum of the four allowances solves the continuous problem.

Adding two disjoint inequalities gives a lower bound on the sum. The best such bound is the maximum over the three pairings. Another lower bound comes from adding the edges of a triangle and dividing by two. With four vertices we can compute all four of those. For each case require an explicit feasible allowance vector matching the largest of these seven lower bounds. Stop interpretation on any mismatch.

## Why triangles are worth checking

Consider readings 0, 1/4, 1/2 and 1 with targets 0, 1/2, 1 and 1, radius 1/8 and L = 2. The first three edge demands are each 1/2 and the remaining edges are zero. The best disjoint sum is 1/2. The triangle forces 3/4 and allowances (1/4,1/4,1/4,0) suffice. The last reading cannot be discarded just because it lies outside the active triangle.

## Decisions and verification

The primary question is whether any night at the primary setting has a triangle bound **strictly above every disjoint sum**. Publish the count and mean excess over the best disjoint bound after dividing by four. Zero is a negative result and no secondary setting can replace it. At each setting report the optimal mean error, number of nights with positive loss and each disjoint bound averaged over nights. A flag revealing only the numerical step permits independent fits to cases (1,2) and (3,4). A flag revealing only weather order permits independent fits to (1,3) and (2,4). A third mathematical pairing (1,4) and (2,3) is a control. This last split would require knowing whether exactly one of two binary attributes holds. Revealing both attributes gives zero by construction.

Check exact rational primal solutions by enumerating active constraints. Verify every edge, endpoint range, and the explicit maximum construction on interval ends, including clipped and overlapping intervals. Recompute lower bounds directly from unclipped centre separations using max(0, |xᵢ−xⱼ| − 2r). Check that increasing L cannot increase the minimum and increasing r cannot decrease it. With r zero, the triangle cannot improve on the best disjoint sum. To see this, if a triangle has a zero demand it cannot win. Otherwise order its three vertices by their targets. The extreme demand is at least the sum of the two adjacent demands by the triangle inequality for point distances. At L zero also recover the median absolute loss. These are exact comparisons with no fitted threshold.

Run `python -B memory/test_robust.py` on constructed cases. Publish this design before applying it to the weather exports.
