# How many extra wet-depth readings suffice?

The [surface criterion](SharedDepth.md) gives an exact measurement count within one known mask region. This is a design calculation for the analytic roughness model. It assumes exact affine measurements of continuous losses, fixed starting fields and permission to read one wet branch wherever required.

Write A for the available measurement rows and T for the coordinate rows required by the target. The least number of additional scalar affine readings that determine that target everywhere in the region is

    rank([A; T]) − rank(A),

where the brackets stack rows. If the signed thickness map is already supplied, include its rows in A. This is a count of scalar readings under the specified model, with no claim about bit rates or noisy sensors.

**Lower bound.** Any sufficient extra rows must enlarge the span of A to contain every row of T. Each scalar reading can increase rank by at most one.

**Construction.** Scan the required zones in order. Keep a zone exactly when its coordinate row is independent of all available and previously retained rows. That zone has a site with a wet branch by definition. Reading that depth gives the loss by subtracting the reading from the known starting depth. This supplies its coordinate row. At the end every required row lies in the span, and the number kept equals the lower bound. A different scan order can give another minimal set.

For example, with three independent losses, suppose roughness requires only the first two zones. Knowing the total loss across all three leaves two more readings necessary. The third loss can absorb any change. Knowing the total over just the first two instead leaves one more reading necessary. The two initial measurements have the same rank. Their relevance depends on which zones enter the target.

This result permits different locations in different mask regions and assumes the region is known before choosing readings. A permanently installed set covering every region can require more readings. The argument also does not cover additional nonlinear observations.

[Implementation](probe_count.py) · [Exhaustive checks on invented systems](test_probe_count.py)
