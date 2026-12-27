# A change in the angle and a change in its frame

When two weather histories tilt the shading normal in different directions, a change of update time can rotate both normals together. A fixed lamp can respond to that rotation. A comparison that moves with the two normals can give a different answer. The [study plan](Plan.md) keeps the two questions separate. A [two-site counterexample](Oblique.md) shows why complete agreement on aggregate scores cannot verify registration. Even [equal distances at every key](Mirror.md) can hide a directional lighting change. In an ideal diffuse model, [five fixed lights](Five.md) recover the signed normal difference at arbitrary upward tilts. For smaller tilts, a [three-light ring](PanelQuant.md) reduced error after rounding but still lost faint differences.

## A reversal with small tilts

The midpoint p of two unit normals and their signed chord x determine the two normals exactly when x is perpendicular to p and shorter than two. They are

    √(1−‖x‖²/4) p ± x/2.

Let p = (0,0,1) and x = (0.1,0,0). Compare two invented responses to a schedule change.

* **Rotate both normals together.** Take the new midpoint q = (40,0,399)/401 and chord y = 0.1 (399,0,−40)/401. The two chords differ by 0.2/√401 in the fixed frame, about 0.00999. Moving along the short great circle from p to q carries x to y exactly. The transported arc difference is zero.
* **Shorten the chord.** Keep p and reduce x to (0.095,0,0). The difference in the fixed frame is 0.005. The transported arc difference is 2(asin(0.05)−asin(0.0475)), strictly positive.

The first response has greater fixed-frame drift and smaller transported drift. All the normals point upward. These constructed normals need not occur in the fitted material. Reversing the direction of a tilt without changing its magnitude also illustrates why comparing just two angle magnitudes can fail.

## What the alignment changes

Write x and y for the early and late wet-minus-dry chords and p,q for their respective unit midpoints. Each chord is tangent at its midpoint since (u−v)·(u+v) = 0 for unit normals. On the tangent plane at p the map

    T(x) = x − (x·q)(p+q)/(1+p·q)

is parallel transport along the shorter great circle. It fixes the direction perpendicular to the plane through p and q. In that plane it sends the unit tangent toward q to the tangent continuing along the circle at q, as substitution shows. If p = q it is the identity. Antipodal midpoints have no unique shorter path.

The original distance E = ‖x−y‖ and the transported chord distance C = ‖T(x)−y‖ satisfy

    E² − C² = −2 (x·q)(y·p)/(1+p·q).

To see this, subtract the squares using ‖T(x)‖ = ‖x‖ and y·q = 0. The sign can go either way. The absolute value of the right side is the alignment allowance B in the plan.

## What the length changes

In one tangent plane the conversion from chord to arc is radial with length function f(r) = 2 asin(r/2) on 0 ≤ r < 2. Put h = max(‖x‖,‖y‖). For r ≤ h,

    1 ≤ f′(r) = 1/√(1−r²/4) ≤ 1/√(1−h²/4) = M.

The same factor bounds both the change in a radius and the distance between two vectors. For lengths r,s and angle α the squared distance is (r−s)² + 2rs(1−cos α). Replacing each length by f of that length multiplies each nonnegative term by a factor between 1 and M² whenever the term is nonzero. A zero term stays zero. This argument also covers a zero vector by dropping the angular term. The radial map commutes with transport.

Thus the transported arc distance A satisfies C ≤ A ≤ M C. Together with the signed identity this gives

    max(0,E²−B) ≤ A² ≤ M²(E²+B).

These inequalities do not guarantee agreement of the two rankings. In particular a large allowance for one predictor can dominate the gap between two fixed-frame scores.

Run `python normal-geometry/test_bounds.py` for constructed cases only. No prediction files are read. This is a geometric sensitivity check and makes no claim to a new transport algorithm.

The [storage protocol](StoragePlan.md) tests whether two-byte normal encodings preserve the schedule ranking and the magnitude of the diffuse response on the original storms.

The [storm results](StorageResults.md) failed the joint criterion. The two-byte slope encoding preserved the primary ranking but its errors exceeded the original drift at both weights. The full-range and restricted transverse controls also missed both accuracy thresholds. The study uses the original 164 previously inspected storm pairs.

Run `python normal-geometry/storage_score.py` for the tables and `python normal-geometry/storage_audit.py` for independent decimal rounding and three-lamp integration. The audit checks 48 rows, 24 comparisons and 12 word counts.

The [material input replay protocol](StateReplayPlan.md) asks how much schedule drift survives when a fixed decoder regenerates normals and roughness from frost and reference coverage.

The [replay results](StateReplayResults.md) show why the target precision matters. With byte frost, rounding coverage preserved the drift comparison. With continuous frost, both two-byte records lost accuracy even though they preserved the full-group ranking. The three-byte control also preserved the ranking after removing pair 30.

Run `python normal-geometry/state_replay_score.py` for the tables and `python normal-geometry/state_replay_audit.py` for separate decimal quantization and ring quadrature across 96 RMS triplets and 48 comparisons.

When both bytes depend on the same thickness, the [exact count](JointBytes.md) gives a 15-bit code for the pair. Run `python normal-geometry/test_joint_bytes.py` to check all witnesses and ranks against a second count.

The [predicted coverage replay protocol](PredictedReplayPlan.md) replaces reference coverage with each prediction’s own coverage. It checks whether the two-byte records are admissible under the shared thickness constraint.

The [predicted replay](PredictedReplayResults.md) kept the primary ranking and passed the byte-frost accuracy criteria. Both two-byte formats still failed for continuous frost. Run `python normal-geometry/predicted_replay_score.py` and `python normal-geometry/predicted_replay_audit.py` for the report and separate checks.

A separate [block layout](JointBlocks.md) covers both frost precisions under the common-thickness constraint. Run `python normal-geometry/test_joint_blocks.py` for the independent counts and byte-level checks.

The [restart protocol](RestartPlan.md) tests whether two warm histories with matching material records give the same first coverage byte after a cold time skip.

The [restart results](RestartResults.md) separate two histories with identical saved codes. Their first nonzero coverage bytes appeared twelve minutes apart in ten-second observations.

![The first nonzero coverage byte appeared at 63 or 51 minutes. Resetting heat gave 3 minutes 10 seconds.](restart.svg)

Run `python normal-geometry/restart_score.py` to reproduce the report, `python normal-geometry/restart_audit.py` to check the trajectories using decimal arithmetic and `python normal-geometry/restart_figure.py` to rebuild the timeline.

The [liquid heat layout](HeatReserve.md) reserves unused pair codes for heat while the surface is liquid. Run `python normal-geometry/test_heat_reserve.py` to check all 65,536 patterns and the single-restart timing bound.

The [repeated reload protocol](RepeatSavePlan.md) compares rounding heat once, rounding after each interval and storing a countdown under known constant cooling. Run `python normal-geometry/test_repeat_save_score.py` for invented controls and `python normal-geometry/repeat_save_score.py` for the [results](RepeatSaveResults.md). A direct binary64 simulation checks each graph transition and every sampled crossing.

The [continuous heat protocol](ContinuousSavePlan.md) measures the length of initial heat intervals where reloading changes the first observed crossing. This removes the alignment of the previous test grid with heat code midpoints. Run `python normal-geometry/test_continuous_save.py` and `python normal-geometry/continuous_save.py` to check rational partitions and reproduce the [interval results](ContinuousSaveResults.md).

The [material restart protocol](RestartMaterialPlan.md) tests whether matching liquid saves yield different registered normals and roughness after cooling. Run `python normal-geometry/test_restart_material_score.py` for invented controls and `python normal-geometry/restart_material_score.py` for the [results](RestartMaterialResults.md).

The [aligned countdown](AlignedClock.md) and [joint event count](EventClock.md) describe what a forecast can preserve when observation times are known. Run `python normal-geometry/test_aligned_clock.py` and `python normal-geometry/test_event_clock.py` for exact boundary controls.

Two follow-ups ask how much information survives storage. The [heat replay protocol](HeatMaterialPlan.md) measures shading errors on the two warm histories. The [trace capacity protocol](TraceCapacityPlan.md) counts how many records would preserve all sampled coverage and frost inputs across the entire initial heat interval. Run `python normal-geometry/heat_material_score.py` for [replay errors](HeatMaterialResults.md) and `python normal-geometry/trace_capacity_score.py` for [exact counts](TraceCapacityResults.md). Run `python normal-geometry/check_restart_claims.py` to cross-check the paper against the restart reports.

The [restart guide](RestartGuide.md) follows the first ice, coverage and material changes in the two histories. The [material gate protocol](EffectiveTracePlan.md) asks which changes in the sampled inputs can affect shading. Run `python normal-geometry/effective_trace_score.py` for the [registered comparison](EffectiveTraceResults.md). The [observation schedule protocol](CadencePlan.md) tests the cost of preserving fewer observations under the same continuous dynamics. Run `python normal-geometry/cadence_score.py` for the [schedule comparison](CadenceResults.md) and `python normal-geometry/cadence_figure.py` for the [chart](cadence.svg).

The [worst-case mismatch protocol](RadiusPlan.md) keeps all observations and asks how many timestamps a compressed sequence must get wrong. Run `python normal-geometry/test_radius_audit.py` for exhaustive small examples. Run `python normal-geometry/radius_score.py` for the [matching bounds](RadiusResults.md). The [heat replay study](../heat-replay/Plan.md) asks how a uniform heat record compares across the full initial interval.
