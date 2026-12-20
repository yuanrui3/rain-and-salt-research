# Can opening a passage rewrite a bank's past?

## Design before computing the comparison

A low patch behind a barrier may stay dry until water finds a path. Suppose the barrier opens in the middle of a time skip. Can we reconstruct the final wet marks by applying today's connectivity to the entire water history? Does remembering when the barrier opened fix the error, even if the final height, overflow and current connectivity are identical?

This is a synthetic extension of the [bank test](ShoreResults.md). It changes connectivity while leaving every surface point and its material coordinates fixed. The motivating observation that a diagonal can change reachability was already known from a separate exploratory enumeration on two- and three-wide grids. We make no discovery claim about graph flooding.

## Prescribed water history and intervention

Use all distinct permutations of (−3, −2, 0, 0, 2, 3) in lexicographic order. Start at 0 and clamp each update to [0,4]. Track spill and unmet demand. Check conservation after every event. The resulting stage is prescribed at one source. Wetting the test sites consumes none of that water. This proxy cannot model flow rates, pools trapped by a closing barrier or a gate's feedback on the pond.

At each tick, apply any scheduled edit first, use the stage after the event and reset every reachable site to moisture 1. Halve every other site's moisture. Start dry, use rational arithmetic throughout and keep equalities at thresholds. All six ticks matter, including idle ticks.

* Place 16 sites at (x,y) in {0,1,2,3}². Site height is 1 + |y−1|. The source is (0,1). Use horizontal and vertical edges and the diagonal from (x+1,y) to (x,y+1) in each unit cell. Edges are undirected.
* A wall crosses every edge between columns 1 and 2, including diagonals. Its crest is 3. The sole passage is the edge from (1,1) to (2,1). Its crest falls to 1 when opened. Other edges outside the wall have crest 0.
* A site is reachable when the source, all vertices and all edge crests on some path are at or below the current stage. The source itself must satisfy this rule.
* Compare three schedules for each history. The passage is always open, opens just before tick 4, or stays closed. The first two schedules end in the same geometry. Their contrast is the primary comparison. The third is a static control.

## Estimators and checks

Use a fresh graph traversal at each tick for the reference, constructing adjacency from triangles. Independently minimize over paths the maximum vertex height or edge crest encountered. Construct the second graph from coordinate offsets. Check the threshold sets against direct traversal at levels 0 through 4 in both geometries. Include a deliberately leaky comparison that removes the crest from all crossing diagonals. It must change at least one reachable set in the closed case. Stop if this control is insensitive.

For each of the three schedules reconstruct final moisture in five ways.

1. Ignore all barriers and use only local site height.
2. Apply the initial graph's reachability thresholds to every tick.
3. Apply the final graph's reachability thresholds to every tick.
4. Keep only the stage records from [the bank test](ShorePlan.md) over the entire history. At every retained timestamp use the graph in force at that tick. This tests whether discarding a dominated stage before consulting geometry was safe.
5. Split at every edit, retain the stage records separately inside each constant-geometry interval and consult its own thresholds. Combine using the latest qualifying **absolute** time for each site. If an interval has no qualifying event, previous wettings still age.

Check the fifth method against the reference using all 32 masks on the five possible internal boundaries. Take the union of each mask with the mandatory edit boundary. This gives 32 distinct partitions for each static schedule and 16 for the opening schedule. Count both mask trials and distinct partitions. Use the actual volume at every split. Verify exact equality of moisture and the last wetting tick, including never wet. The initial and final graph methods must be exact on both static schedules. For the opening schedule verify that freezing the initial graph never increases moisture and freezing the final graph never decreases it. Track failures and stop interpretation if any required identity fails.

## Reporting and falsification

For each schedule and method report histories and sites with nonzero final error, denominators, maximum absolute gap and first maximizing history and site in lexicographic order. For zero maximum report no witness. Also give results for the opening schedule separately for positive and zero spill, including empty strata. Report the split check count, maximum retained entries over true edit intervals before adding optional partitions, and peak and final levels of the primary witness.

For the primary comparison, pair each history with itself under the two schedules ending open. Report how often the final moisture differs and the largest site gap with the first maximizing history and site. If every pair ties, this test provides no evidence of dependence on opening time. We expect method 4 to be exact here. Opening only lowers the path thresholds, so if an earlier stage reached a site, every later equal or higher stage also reaches it. Treat a failure of this implication as a reason to stop and audit. No post hoc switch to a closing passage.

Finally send the two primary profiles through both frozen functions with the [same checks and channel distances](ShorePlan.md). Set (u,v) = ((2x+1)/8,(2y+1)/8). Report counts above 10⁻¹², maxima and first maximizing histories within 10⁻¹², separately by function and channel. Independently verify by scalar evaluation. A constant function must give zero contrast. Report zero contrasts as such. These are uncalibrated sensitivity tests. No retraining, new material phases, perception claim or engine performance inference. Publish this design before scoring.
