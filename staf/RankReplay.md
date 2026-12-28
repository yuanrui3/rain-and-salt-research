# The same seven bytes witness every tie

For the hybrid with reference normals and neural roughness, one observation suffices to demonstrate all 156 possible ties across both sources. The bytes **61, 61, 62, 61, 62, 62, 62** are attainable for every affected AB candidate. They also fit BA template 222. Each candidate can use its own allowed gain and errors.

The [scalar check](rank_replay.py) reconstructs frost and illumination separately from the [panel calculation](RankHybrid.md), reusing the same material evaluator. It bounds each coordinate independently over all permitted gains. That loose screen admits at most 76 reference pairs and 80 neural pairs. Independently, intersecting the seven gain intervals needed to produce the specific bytes above gives a lower bound. The two sets of pairs coincide exactly. This establishes existence of one common witness. Other byte vectors may also work.

For template 222 the feasible gain interval begins at 0.999 and ends just below approximately 0.999337116. This interval describes that template and that observation. It does not constrain every possible tie.

The [plan](ObserverReplayPlan.md) preceded the scalar replay. The [report](rank-replay.txt) gives the order, normal and roughness source (0 reference, 1 neural), number of one-step candidates admitting the witness and first indices. Screen rows give actual material, template normal source, actual order, pair count, counts of distinct actual and opposing indices and up to five opposing indices. All comparisons reuse the original synthetic cases.
