# When a normal returns but a direction does not

Imagine a small directional mark on a film. The large-scale normal changes while the film evolves. One proposed way to carry the mark between updates is to move its orientation along the shortest great circle between successive normals. If a time skip saves only the initial and final large-scale normals and the initial mark, can it reproduce the result of every finer update sequence?

**No, even with exact real numbers.** The missing information is a rotation about the final normal. This effect is called holonomy. It matters only if the direction is meant to follow the intermediate path. A mark attached to a fixed texture frame has a different update rule.

## Two histories that end at the same normal

Start with normal z = (0,0,1) and tangent x = (1,0,0). In one history the normal remains z for three steps. In the other it visits

    z → p = (3/5,0,4/5) → q = (0,3/5,4/5) → z.

Both histories can have the same elapsed time. Apply [shortest-path transport](README.md) on each leg. The successive directions on the second history are

    (4/5, 0, −3/5)
    (40/41, 36/205, −27/205)
    (40/41, 9/41, 0).

The first history leaves x unchanged. All normals have positive vertical component. No poles in the transport formula, quantization, noise or fitting are needed for the difference. Backtracking along z → p → z leaves x unchanged too. It is the path that matters.

For a family of such loops replace 3/5 by a = 2t/(1+t²) and 4/5 by b = (1−t²)/(1+t²), with 0 < t < 1. The first step sends x to (b,0,−a). On the next leg the correction adds ab(p+q)/(1+b²). On the last leg the x component stays fixed and the y component becomes a²/(1+b²). The final components are

    (2b/(1+b²), a²/(1+b²), 0)
    = ((1−t⁴)/(1+t⁴), 2t²/(1+t⁴), 0).

The rotation angle is 2 atan(t²). Halving a small tilt therefore cuts this effect to about one quarter for a single such loop.

## What compression can and cannot do

For a signed tangent response of length r, the two targets are separated by 2r/√82 at t = 1/3. An endpoint-only decoder must give the same answer to both. By the triangle inequality its worst error is at least r/√82, attained by the vector halfway between the targets if its length is unrestricted. A fixed-length decoder still obeys the lower bound. For r = 0.1 radians the bound is about 0.011 radians in tangent-vector distance. This is no estimate of perceived image error.

## A sharp orientation budget

The possible twists cover the full circle even with positive vertical components. For any target angle φ in [−π,π], repeat the loop three times with t = √tan(|φ|/6). Each circuit contributes |φ|/3. Reverse the path for negative angles and stay still for zero. Every history has nine steps and the same start and finish. The maximum t is √tan(π/6) < 1.

If the path is known **when encoding**, one extra angle suffices to describe the relative rotation of an entire tangent frame at this site. Apply the inverse of the direct transport, then transport along the path. Both maps preserve lengths and orientation, so the composition on the destination plane is a rotation.

Suppose r > 0 is known, the decoder must preserve length and the only path information is a fixed k-bit code. Write N = 2^k. The worst-case tangent error over this family, minimized over all such codes, is exactly

    2r sin(π/(2N)).

Among at most N possible decoded directions, some consecutive gap is at least 2π/N. The middle of that gap is an attainable direction. Its angular distance from the closest decoded direction is at least π/N, giving the stated chord error. A uniform circular code attains the bound by rounding to the nearest direction, including across the wraparound. For zero bits the length constraint matters. If arbitrary output lengths are allowed, predicting zero has worst error r over the full circle.

## How much does a tilt limit buy?

Restrict the encoder to histories of m such loops, each traversed either way, with every visited normal within β of vertical, 0 < β < π/2. Since the tilt is 2 atan(t), the reachable twists modulo a full turn fill the interval [−H,H], where

    H = min(π, 2m atan(tan²(β/2))).

Each loop contributes at most the uncapped single-loop value. Every angle inside the interval can be split equally among the m circuits. A decoder direction can cover at most 2δ radians of that arc at angular tolerance δ. Thus N directions need δ ≥ H/N. Dividing the interval into N equal parts and storing the bin centers attains that limit, giving worst error 2r sin(H/(2N)).

For example, 20 loops limited to 10° tilt give H ≈ 17.542°. To keep tangent error below 1% of r, five bits suffice and four fail. With unrestricted twists nine bits are necessary and sufficient. The four-bit difference assumes the restriction is known to both sides. This example concerns only the prescribed triangular loops. A tilt limit alone does not impose this particular twist bound on arbitrary paths.

This accounts only for orientation at a single site. It excludes spatial correlations, a prior on paths and errors in the known endpoint normals. If intermediate states were never computed, extra storage alone cannot supply that angle.

The [pond comparison](Results.md) deliberately specifies a direct path between two observed midpoints. Its result does not assume that an evolving surface actually followed that path. The example here uses invented states only. It gives no evidence that path transport is the right physical model of the film.

Run `python normal-geometry/test_loop.py` for exact rational examples and an independent moving-frame calculation.
