# Supporting analyses for the ice and shading study

Return to the [working paper](PAPER.md). Sections A and B examine the pond experiment. Sections C and D use separate synthetic samples. Section E describes what different references can establish.

## A. Mechanism

We ask whether changing the update schedule can change the frost contrast when the underlying state contrast stays fixed. The answer depends on which schedules and states are possible.

On a [finite grid](penalties/Equal.md), 2,774 quadruples had exactly zero drift in the full state contrast. Among them, 1,876 had nonzero drift in continuous frost. Rounding created 40 additional cases and erased none. These counts include combinations that the solver can exclude, such as rime on a fully melted surface. They establish a mechanism without estimating its frequency in weather data.

The [pond solver itself](reachable/Results.md) produced this effect on one constructed weather pair. Changing the final 32 minutes from steps of 8 and 24 minutes to two equal steps shifted rime in both histories by exactly −529/703125. The heat and rime contrasts stayed fixed. Because the ice thicknesses differed, the continuous frost contrast changed by −5.99 × 10⁻⁶. Both material models registered a change with continuous frost. All readings rounded to the same byte, removing the drift. Reversing the two unequal steps also gave zero drift. That last comparison uses the reflected timing of our main experiment, so this example cannot explain its empirical results.

For the uncorrected cell we can [rule out that mechanism under reflected timing](reachable/Reflection.md). With constant forcing and two unequal steps exchanged, suppose the shorter step leaves some rime relaxation unfinished. If both thickness and rime contrasts stay exactly fixed, so must the frost contrast. With positive deposition and relaxation, two intervals of starting heat can give a nonzero shift in ice state. The rime shift distinguishes the intervals and the thickness shift identifies the starting heat within each. The training generator satisfies the rate condition. This implication concerns exact equality and makes no prediction about learned endpoint corrections.

With fixed rates, [a bound on continuous frost drift](reachable/Near.md) also covers small departures from equality. The corresponding guarantee fails for eight-bit frost. For two liquid starting states approaching the same rounding threshold, the drift in thickness contrast approaches zero and the rime contrast stays fixed. Continuous frost drift approaches zero from below, while the stored difference changes by one positive code. The vector solver reproduced this reversal down to an initial gap of 9.54 × 10⁻⁹ mm ice equivalent. The example gives no estimate of frequency or visibility.

In that narrowest floating-point example the [coverage weight](reachable/Material.md) was only 0.000443. The one-code jump produced about 7 × 10⁻⁷ RMS roughness drift with either material. Opening the mask raised that to 0.00158. Coverage therefore matters when interpreting the size of the shading drift.

Can reversing weather alone produce the threshold crossing? With [a common starting heat](reachable/OriginResults.md) chosen for ten-second replay, all five constructed event pairs gave a positive one-code drift despite negative continuous drift. Keeping that starting heat and refining only the earlier replay removed four of the five reversals. This establishes that the crossing is possible and sensitive to how the preceding events are integrated.

## B. Sensitivity

The primary comparison changes the penalty on drift in the weather response. Both histories use the same schedule in each contrast.

**What if coverage also comes from the prediction?** When we [calculated coverage from predicted thickness](coverage/Results.md) on the same pairs, the higher weight increased roughness drift by 16.34% and normal drift by 17.84% with the neural material. The analytic material also showed both increases. This sensitivity check kept the target fixed and used the original eight-bit frost predictions.

The pooled direction concealed [one strict reversal in 164 storm pairs](coverage/PairResults.md). On that pair, higher minus lower normal drift changed from +7.22 to −16.60 millionths for the network and from +8.55 to −15.64 millionths for the analytic material. Neither material showed a strict reversal in roughness. In each channel, five ties became decisive under predicted coverage.

We then [substituted coverage separately](coverage/SwitchResults.md) for each combination of weather order and schedule on the selected pair. Only the lower-weight fit changed an input. Under the early schedule for the wet-first history, its coverage code rose from 127 to 128 while its frost code stayed at 13. The 16 substitutions therefore produced only two distinct coverage configurations. The lower-weight fit’s normal drift increased enough to put it behind the unchanged higher-weight fit. This explains the selected exception without establishing a visible difference.

**What if the largest drifts matter most?** [Averaging the k largest pair magnitudes](penalties/TailResults.md) separately for each fit preserved all five pooled directions when k included all 164 pairs. The higher weight increased the single worst thickness drift despite lowering pooled RMS. For eight-bit roughness the maximum tied, and the higher weight reduced the average of the worst two through eight. For eight-bit normals and both continuous material channels, no nondecreasing convex loss on the pair magnitudes favoured the higher weight on this fixed set. Removing a storm changes the set and can still reverse the comparison.

An [independent check from pooled and omitted RMS values](penalties/Archive.md) recovers all 818 nonzero directions out of 820 comparisons. The two tied maxima remain unresolved at the precision allowed by that check.

**Does the eight-bit result depend on the rounding convention?** We held the predictions and coverage fixed. For predicted frost in code units x we used floor(x + u), with one offset u between zero inclusive and one exclusive for every surface, solver schedule and fit. The original rule uses u = 1/2. At that setting the higher penalty increased drift for frost, roughness and shading normal. Across the [full range](offset-sweep/Results.md), all three increased together over 40.33% of offsets and decreased together over 34.53%. The remainder contained mixed signs or ties. These percentages measure sensitivity to the numerical convention on the same synthetic predictions.

![The three drifts increase together for 40.33% of offsets and decrease together for 34.53%. Excluding pair 30 from scoring changes the shares to 38.32% and 41.91%.](offset-sweep/share.svg)

**What if the histories update at different times?** We [changed only the pairing of the existing predictions](schedule-pairs/Results.md). Each history still used each checkpoint half the time. The thickness response error for the higher interaction weight minus the lower one went from +0.000001284 mm under matched timing to −0.000010818 mm under independent timing. Both errors rose, with a larger increase for the lower weight. The two-second reference gave the same reversal. Switching only storm 153 to opposite timing also reversed the ordering. The coarse solver retained smaller errors than the higher weight on every measure for every subset of such switches. This sensitivity concerns how the histories are compared. The original drift measures and failed joint decision remain unchanged.

**Could simultaneous lighting reverse the result?** Ten of twelve lamps individually showed more light-response drift at the higher training weight. We [combined their signals before scoring](area-average/JointResults.md) within each group. Every fixed mixture of the seven agreeing planar directions and every fixed mixture of the three agreeing off-plane directions still gave more drift. At the mixture minimizing that increase in each group, however, the higher weight gave smaller error against the fixed target. These are retrospective subsets of synthetic lamps.

**Does the way we combine lights affect accuracy?** Under [four equally weighted off-plane lamps](area-average/JointResults.md#does-averaging-the-lamps-change-which-model-is-more-accurate), scoring each lamp separately favoured the lower weight. Combining the signals first favoured the higher weight. The eight planar lamps favoured the lower weight either way. This comparison uses all lamps in each group, including the two exceptions for drift.

### Removing a storm from scoring or from training

![Refitting changed the sign of 36 roughness comparisons and 27 normal comparisons with eight-bit frost. It changed one of each with continuous frost.](deletion/deletion.svg)

![Of the 67 pairs with lower thickness drift, 47 tied on both material drifts with eight-bit frost. With continuous frost, both material drifts fell in 28 pairs and rose in 26.](penalties/paired.svg)

### What a stored reading can replace

The pond experiment involves three different questions about memory. The stored values needed to shade the current patch need not determine the future physical state. A mark carried by a moving frame would introduce a third question, but the registered material here carries no such mark.

**Shading the same patch.** The [registered material](shelter/check.py) takes frost, coverage, surface coordinates and a fixed detail seed. A [replay](normal-geometry/test_frame.py) repeated all 256 byte inputs under three masks at 16 sites. After intervening calls, both the analytic and neural readouts reproduced their original outputs exactly. Earlier events affect the result through the supplied inputs.

**Preserving a difference.** The actual frost packing rule uses only indices 0 through 217. Holding coverage fixed between the original and decoded input, we measured worst errors over all sites and masks. A [coverage bound](frost-code/Coverage.md) puts each maximum at full coverage. For both materials, the [ordered integer codes](frost-code/Results.md) needed 218, 73 and 32 bins at endpoint tolerances of 1/510, 1/255 and 2/255. Uniform bins matched those counts.

The [direct test](frost-code/SignedResults.md) asks for the signed response at tolerance 1/255. For any distinct even inputs, some output at some site differed by more than that amount under full coverage. A shared decoder that received the same label for both would erase the difference. This proves the lower bound of 109 labels even without an ordering assumption. Reconstructing each odd index as its even predecessor bounded signed roughness error by 0.002423 and signed normal error by 0.001190 for both materials. The seven-bit code applies independently to each reading. A joint code for a pair of visits lies outside this test.

**Advancing the physical state.** The [constructed collision](frost-code/test_state.py) begins with rime fraction 0.8 and stored coverage, thickness and frost bytes (255, 41, 173) on both branches. A common half hour removes 56/85 mm of ice from both. The resulting bytes are (218, 24, 81) and (220, 25, 82). A predictor given just the common initial bytes and forcing must miss at least one branch. This ambiguity precedes the seven-bit encoding.

### When a moving frame would require extra memory

The transported comparison in §3.1 aligns two signed tilts along a specified short arc. Incrementally transporting a directional mark between visits would be a different operation. A [closed path of normals](normal-geometry/Loop.md) can leave such a mark rotated when the normal returns to its original direction. The following budgets are for invented paths, a known mark length, a length-preserving decoder and less than 1% relative vector error. They count only the residual orientation.

* **9 bits** cover any final twist.
* **5 bits** cover twenty triangular excursions from vertical with a 10° tilt limit.
* **7 bits** cover sixty steps starting and ending at vertical with a 10° tilt limit.
* **4 bits** cover those sixty steps if each turn is at most 2°.

For the last case, bounding each edge separately failed to establish that four bits suffice. [Tracking feasible tilt through the path](normal-geometry/Cap.md) bounded the twist by 0.159304 radians. An explicit family of paths ruled out three bits. These costs do not apply to the fixed pond material.

### Tracing the change back to frost

**Why did continuous frost drift rise?** A [decomposition of the same predictions](drift-terms/Results.md) separates changes in the physical contrast from shifts shared by the two histories. Before coverage, the two squared contributions together fell by 9.25 × 10⁻⁹. They also cancelled each other less. The cross term rose by 17.82 × 10⁻⁹, leaving a net increase of 8.58 × 10⁻⁹ in mean squared drift. With reference coverage, the squares alone already increased. Both overall increases reversed when pair 30 was omitted from scoring.

**Could a different path change that explanation?** The two contributions [can switch signs in a constructed example](path-bounds/Plan.md#synthetic-witness). On these 164 pairs, however, the [bounds for every path](path-bounds/Results.md) along which neither thickness nor rime reverses direction give the same conclusion before coverage. The sum of squares fell by at least 7.57 × 10⁻⁹ and the cross term rose by at least 16.15 × 10⁻⁹. The two contributions therefore cancelled each other less under every such rule. The bounds apply to these fitted predictions. They leave the sensitivity to omitting one storm unchanged.

**Which storms accounted for the increase in frost input drift?** With continuous frost, one pair contributed more than the net increase. With eight-bit frost, that pair contributed nothing to the increase. Before applying the coverage mask, we [reconstructed its contribution](penalties/Cancellation.md) by subtracting the sum over the remaining 163 pairs from the full sum. The table shows changes from the lower to the higher interaction weight in summed squared drift. We multiply frost by 255 before squaring so both columns use squared code units.

| Storm pairs | Continuous frost | Eight-bit frost |
|---|---:|---:|
| Pair 30 | +0.276872 | 0 |
| Remaining 163 | −0.185395 | +11 |
| All 164 | +0.091477 | +11 |

The magnitude of pair 30’s drift rose from 0.646 to 0.833 codes before rounding. After rounding, its magnitude was one code at both weights. The entire rise from 23 to 34 squared codes came from the other 163 pairs collectively. These totals neither identify the sign of the pair's drift nor measure its contribution to the final shading. [Small scoring checks](penalties/test_scores.py) illustrate why the order of rounding, differencing and pooling matters.

## C. Defrost

The windshield experiment compares the change caused by idling with automatic defrost across two weather orders. The baseline predictor knows the order. The augmented predictor also sees a four-bit frost reading on arrival.

We next [changed only the reliability of the saved order flag](flag-reliability/Results.md). At a 10% probability of error per history, independent mistakes gave a smaller interaction error than using five adaptive frost bits alone (0.29872 versus 0.52417) but worse balanced sign accuracy (74.32% versus 76.08%). At 28.125% error the order-aware forecast still had lower interaction error under independent mistakes, yet lost when the two flags were always wrong together. Pairing could not change mean endpoint or action errors at a fixed rate. These are assumed failure probabilities in the two-second replay.

A single flag must apply across the windshield. On [85 of the 512 nights](flag-reliability/Surface.md), two sites favoured opposite error pairings for their normal vectors. Enforcing one pairing per night reduced the range of expected normal errors by only 0.00374% relative to letting each site choose independently. For roughness there was no reduction. The two-second replay thus separates a detectable violation of shared history from its small effect on the aggregate score.

### How lighting and site identity affect the comparison

Under [synthetic lighting](sensitivity/Lighting.md), the same reading reduced shaded interaction error by 31.3–34.4% across three materials, two light groups and two replay steps. A [fitted table with a quadratic term](lookup/README.md) used 894 coefficients and beat the network on endpoint error throughout. Small neural advantages on the interaction under four off-plane lights disappeared when one light was removed in a post hoc check. The table exploited knowledge of the analytic target. No independent photograph entered this comparison.

The [assignment rules](availability/Transfer.md) separate two kinds of exclusion. Each forecast fold excludes 128 whole nights, 32 for each of four surface phases. The scalar model does not receive the phase. Both material fits exclude all four phases during calibration, but the same phases recur across forecast folds. Each phase also selects its own set of sampling locations. Omitting a phase therefore changes the nights and locations together with the surface pattern.

A [site identification test](sensitivity/Sites.md) exchanged entire reference traces between mutually nearest probes. Each exchange applied to both forecasts and all 128 nights using that surface pattern. Across all 12 comparisons, the extra frost reading still lowered shaded interaction error under every allowed exchange pattern. Each of the 8 material rankings with forecast states could reverse under at least one allowed pattern. In 3 of those comparisons, one pair exchange could erase a strict preference. The original labels are known. The test measures sensitivity to losing them, without estimating how often such errors occur.

With [balanced lighting histories](display/Order.md), the arrival reading still reduced interaction error in all 12 comparisons across the full range of common two-frame blend weights. With replay states, the table retained its advantage over the neural material in all four comparisons. With forecast states, changing the previous light and blend weight could reverse six of eight material rankings. Bounds were inconclusive for the other two. These are numerical results for a linear blend on the same synthetic nights. They do not quantify visible differences.

[Who chooses the light?](display/Scope.md) The forecast using the arrival reading won all 12 comparisons under any single mixture shared across all nights and sites within each light group. Allowing one direction per night, selected using that night's errors and applied to all 64 sites, could reverse all 12 rankings without blending. For the two materials evaluated with forecast states, even one fixed direction for the whole study could reverse the ranking in each of eight comparisons. These are worst cases selected separately for each comparison. They do not estimate how frequently a camera or renderer encounters them.

With [uniform random light choices](sampling/README.md) independent of the errors, the forecast using the arrival reading won all 12 comparisons under every global and four-fold assignment. With one independent draw per night in each light group, the probability of losing any of these strict wins was bounded above by 10⁻⁹⁹. Material rankings were more fragile. At least one table versus network ranking reversed in 14 of 32 global assignments (43.75%) and 759,852 of 1,048,576 fold assignments (72.47%). A [sixth-moment calculation](moments/README.md) puts the probability of at least one strict material reversal under nightly draws at **15.18% or more**. Its exact value remains unknown. These probabilities describe light selection on fixed synthetic responses.

## D. Registration

We compare the network and fitted table on roughness and normal vectors at simulation times of eight and twelve seconds. A single translation of up to 2.5 mm per axis moves the reference for all four comparisons.

**Could the same shift favour one material throughout?** We [kept one reference offset](shared-shift/Results.md) across both channels and both active times. At perfect alignment the table won all four comparisons. Across the square of allowed translations, the table kept that four-way lead on 0.004% to 0.006% of the area. The network won all four on 27.693% to 27.716%. Only nine of the 16 strict ranking patterns were possible. The two materials still beat omission throughout the square. Area measures sensitivity to displacement. Estimating how often a ranking changes in practice would require the distribution of registration errors.

![Shared reference shifts that favour one material at eight seconds need not do so at twelve seconds.](shared-shift/alignment.svg)

**Can separate error histograms tell us how often the network wins?** We [kept each shift coordinate uniform](registration-law/Results.md) over the same range. Independent coordinates gave the network all four wins with probability 27.69–27.72%. With the same marginal distributions, one pairing of coordinates gave zero such wins and another gave 123/256 (48.05%). Even with independent fair signs, two ways of pairing the magnitudes gave 20.70% and 34.38%. Both had zero correlation. These constructions show why a calibration record should retain horizontal and vertical residuals together. They do not estimate the distribution of any camera's errors.

**Would checking correlation settle the ranking?** No. We constructed [two distributions with zero correlation](registration-law/ZeroCov.md) that preserve the same uniform marginals and yield neural four-way win probabilities of 0% and 48.05%. Each distribution uses a different pairing of shifts. The comparison below of mean errors uses the original distributions.

**How strong must the dependence be to move that probability by ten percentage points?** Write A for the largest allowed fractional departure of the joint density from the independent density, in either direction. With A = 0.5 the probability can change by [less than 8.55 percentage points](registration-law/CovLimit.md). We removed the part of the win indicator predictable from a single axis because its mean cannot change when that marginal is fixed.

A [balanced assignment](registration-law/CovFlow.md) brings us within 0.01064 percentage points of the largest possible change at A = 1. [Refining only the integration](registration-law/CovRefine.md) shows that a ten-point change is impossible at A = 0.5969 and feasible at A = 0.5978. The exclusion allows any correlation. The example achieving the change has zero correlation. These bounds use a density limit chosen for sensitivity analysis. Applying them to a real camera would require evidence for that limit.

**Can a material win on average without ever winning all four comparisons together?** Under the pairing with zero probability of a simultaneous neural win, [the network had smaller expected squared error](registration-law/Means.md) on each channel at both times. With each shift coordinate still uniform over ±2.5 mm, even arbitrary dependence could change each mean difference by less than 24% of its independent magnitude. No mean could reverse or tie. The result depends on the marginal distributions. At perfect alignment the table won throughout. We have no evidence these small synthetic differences are visible.

**How much can the two measurement widths differ?** In the [square averaging test](area-average/ToleranceResults.md), widening the reference by about 0.029 mm relative to the predictions could flip one of four comparisons. A common pair that flipped all four required about 1.954 mm of mismatch. When the predictions covered at least as much area as the reference, the fitted table won throughout. These synthetic thresholds concern the sampling of material fields before lighting.

![Expected reductions in material error stay positive under all pairings with the specified uniform marginals.](registration-law/means.svg)

### Which parts of a changing film do the measurements identify?

For the [piecewise uniform drying experiment](contact/ZoneResults.md), the following criterion applies to any finite number of zones. Fix the two starting fields, the loss range in each zone and the final wet masks of both branches. Ignore any zone whose loss is already fixed. Within the remaining product of intervals, write the observations as c + Aℓ and the signed film response as d + Bℓ, where ℓ lists the losses. Here the readings are exact totals or depths. The masks are already fixed. At each site a wet branch contributes a slope of −1 in its zone and a dry branch contributes zero. Thus a row of B vanishes when both branches have the same wet status.

**Criterion.** On continuous intervals of positive length, the observations determine the entire signed film response precisely when every vector annihilated by A is also annihilated by B. Equivalently, the rows of B lie in the row span of A. Neither full recovery of the loss vector nor a distinct measurement at each site is necessary.

**Proof.** If two observations coincide, their loss difference h satisfies Ah = 0. If Bh = 0 as well, the signed fields agree. Conversely, suppose Ah = 0 but Bh differs from zero. Start inside every free interval and move a sufficiently small positive distance along h. The new point stays in the same mask region, the observations agree, and the response changes. This proves both directions, including intervals with open ends. The row statement follows by taking orthogonal complements.

For integer loss values the exact test instead asks whether any feasible integer difference h satisfies Ah = 0 and Bh ≠ 0. A continuous direction can exist even when every nonzero integer step along it is too large. In the region with 41 and 32 wet sites on the stamped branch and none on the other, the shortest such step has absolute coordinates 32 and 41, while the available integer spans are only 31 and 32. This explains one discrepancy without assuming that the simulator's discrete grid represents all physically possible losses.

The criterion concerns the signed thickness field. Where both branches stay wet, matching thickness differences can coexist with different absolute thicknesses. A nonlinear material can respond to those absolute levels. The criterion alone cannot certify the normal or roughness contrast.

## E. Measurement

### A moving target and a fixed target

The reference matters when measuring drift. In a [separate check](penalties/Conditional.md), we gave each material and the analytic target the same four frost codes. Across 6,906,894 ordered quadruples with unchanged input contrast, the base produced zero drift but missed the target’s changing response. Its RMS errors in roughness and normal drift were 0.009881 and 0.003876. The neural material changed more and had smaller errors of 0.000372 and 0.000539. Here the target follows the supplied inputs. In the storm comparison the reference for each history is fixed, so faithfully rendering a spurious state change still counts against the full system.

A [fitted 24-knot table](penalties/Choice.md) changed the conclusion by channel. Its roughness drift error was smaller than the network’s (0.000070 versus 0.000372 RMS), while its normal drift error was larger (0.000595 versus 0.000539 RMS). Both rankings held for shifts of one code. This test uses one surface phase and an analytic target whose structure informed the table design.

An [earlier windshield test](lookup/README.md) asked a different question. With reference states in two groups of 128 nights each, the table had smaller errors on all four measures. These were endpoint roughness and normal angle after idling, plus the signed roughness responses to weather order and to idling with defrost. On longer nights with predicted state, the intervals for the two response differences included zero. The code comparison above measures a difference of normal vectors across histories and schedules. A smaller angular error at one endpoint need not predict a smaller error in that difference. The two tests also used different inputs, so we cannot isolate the effect of the metric.

### Sequential and simultaneous lights

A measurement can introduce a third source of variation. [Kim, Wilburn and Ben-Ezra, Eq. 4](https://www.microsoft.com/en-us/research/wp-content/uploads/2010/09/Kim-ECCV-final.pdf#page=3) model changing orientation at fixed reflectance. [Gu et al., §4](https://www.cs.columbia.edu/CAVE/publications/pdfs/Gu_TOG06.pdf#page=3) discuss the need to capture changing materials quickly. In our [synthetic check](contact/Sweep.md), a flat surface brightened while four lights fired in sequence. In 8 of 24 orders, a tilted surface with constant diffuse gain could explain the same readings. In one such order, the [three-light predictor](contact/Withheld.md) reproduced 4 of 4 excluded readings exactly and got 0 of 4 simultaneous targets right. A good prediction under a new light can therefore preserve a timing error. To interpret a signed difference between histories, establish a common measurement time independently of the solver schedule.

### What must survive a time skip?

A [two-pond example](spill/Storage.md) shows why the next action matters. Two weather histories give the same final upstream volume and the same total overflow for every initial level. Moving that overflow across a fixed withdrawal leaves the receiving pond empty in one case and full in the other. For these bounded stores with immediate transfer, splitting the skip at known downstream actions suffices. If the action time can change after saving, a [binary rainfall example](spill/Queries.md) reduces exact replay to counting rainy ticks up to the chosen time.

In a [synthetic shoreline test](spill/ShoreResults.md), the final volume, peak, overflow and unmet demand agreed in 855 pairs of histories. Moisture differed in 192 pairs. Both fixed material functions transmitted all 192 differences to roughness and normals when we used moisture as a test input. At most two timestamped water levels recovered the entire profile under every split here because the pond reached only two positive levels. No overflow occurred in this test. The invented drying law and frost materials do not establish the appearance of real banks.

We then varied the time at which a [passage across a barrier](spill/GateResults.md) opened. Final geometry and every water level were identical in the paired branches. Only 5 of the 360 pairs ended with different moisture. A single list of timestamped levels was sufficient because opening the passage never raised the level needed to reach a site. Applying the final geometry to past water levels lost this distinction. The [argument](spill/PassageLemma.md) depends on the direction of the edit and the full reset at each wetting.

A pointwise question is cheaper. Given uncertain heights, must the opening time affect this site after the skip? For integer water levels, independent height offsets smaller than one level and a single moving crest, [four terrain settings](spill/Pointwise.md) suffice to find the minimum moisture difference at each site. We computed open and closed access under each setting. This recovered all 5,760 decisions in the [exhaustive comparison](spill/DatumResults.md), including the six guaranteed differences. Different sites may attain their minima on different terrains.

A [drying clock](spill/ClockBound.md) illustrates why testing only the end of a skip can be misleading. Plot cumulative drying loss against cumulative clock time. At a fixed clock scale the largest error in log moisture over all reset and return times equals the vertical width of the narrowest enclosing strip with that slope. In a four-tick control the scale matching the total gives worst error 2. The optimal scale reduces that to 4/3 but misses the total by 4/3.

Knowing [when the water reached each site](spill/ReachableClock.md) rules out some dry intervals. In the same four-tick example the best scale changed from 2/3 to 2 for a single low site and to 1 when a higher site was included. A stack of past wet counts suffices for the maximum at a given scale when every wet set is a prefix of one site ordering and all sites share rates.

In the [material test](spill/ResponseResults.md), the centered neural estimate constrained the two output channels more tightly than the full range in all eight comparisons. This is a weak benchmark. At a twofold input ratio, a separate check after scoring gave a tighter roughness limit from the input multiplier and correction clamp alone, 0.57 versus about 0.649 with the centered estimate.

The [follow-up](spill/ChordResults.md) kept the same inputs and network. Accounting for the smaller multiplier on one correction lowered the centered roughness limit to 0.489305 at the twofold ratio. For unit normals the corresponding bound fell from 0.483478 to 0.315968. Geometric normalization tightened it further to 0.312098. The largest sampled chord was 0.063144. These inequalities constrain a single change. Comparing the drift of two predictors also requires information about how changes align across histories.

A [trail example](trampling/Timing.md) separates action timing from update timing. Five passes at once cannot match both losses left by five spaced visits, even with the best choice of batch time. Splitting a recovery interval without moving the passes leaves both signals unchanged. In a [two-site version](trampling/Patch.md), the two histories’ patch averages of the first loss agree at departure and at the end of a skip but [differ by 1/48 midway](trampling/Return.md). Saving the signed difference between sites alongside the mean suffices for exact updates under this law. We have no estimate of that discrepancy in a forest.

Even a reading that separates those histories at every fixed setting can fit either history if the setting is unknown. A [half-loss reference](trampling/Calibration.md) is optimal for one invented quadratic response family. In a [separate test of two ice materials](trampling/Readout.md) with equal-mean frost patterns, a half-frost reference improved roughness separation at just one of 16 points with coincident coordinates. Full frost helped at two different points. These are material readings on a training phase. We did not test whether players could see the differences.

When only intervals at saved times are known, [one feasible interpolation](return-grid/Centre.md) attains a worst-case error of half the widest range at the requested times. This holds for nonincreasing histories with or without convexity. Taking the midpoint separately at each time can violate convexity. In a [retrospective check of measured track volumes](return-grid/Results.md), separate midpoints violated convexity on one plot. For the actual measurements, the worst individual discrepancy accounted for the entire extra tolerance needed to fit all intermediate surveys together on each plot.

### The difference between tracking grains and revisiting sites

A surface site can also change which grain it contains. [Neiderbach et al.](https://arxiv.org/pdf/2207.02897#page=8) fitted the outward and upward displacements of sand grains by their starting radius. In a [hypothetical continuous sheet](transport/Results.md) using their power fit, the grain reaching 7.5 cm started 2.12 mm closer to the impact. Treating the fitted rise as a height at the original coordinates gave a tilt of 2.355°. Moving each grain and accounting for the change in spacing gave 3.011°. At five other sampled sites the choice between the two published fits mattered more than this coordinate correction. The observed tracks do not establish a continuous sheet or calibrated normals.

### Observations between wheel passes

Observation spacing alone can hide a discrepancy. In a [field survey of repeated wheel passes](traffic/README.md), the LKT plot's measured surface volume never increased at ten-pass checkpoints. Between passes 25 and 30 it rose by 8 L. A nonincreasing curve needs at least 3.5 L of extra tolerance per observation after allowing for printed precision. This concerns measurement schedules. It cannot identify a physical cause or test a solver.

The same study compared two methods on a different plot, UAT. Its 12 post-pass surveys included three early visits omitted from the shared volume table. Using [only the reported dispersion of differences](traffic-spectrum/Results.md), the root mean square disagreement about successive volume changes must have been at least 11.72 L on the full schedule. Restricting the question to the nine post-pass visits in the volume table reduced that lower bound to zero. The summaries cannot identify which method was closer to the true surface.

[Allowing a constant offset after uphill passes](pass-direction/Results.md) reduced the LKT discrepancy to 3 L on the positive-pass schedule. All optimal offsets were between −8 and −1 L. Requiring that the average loss per pass also never increase changed the optimal offset to +7.675 L. Under this stronger assumption one offset required 4.317 L more tolerance than separate curves for the two directions. The gap was zero on the other two plots. The inferred sign therefore depends on the assumed damage law.

### Snow and the detector response

**What do measured surfaces tell us?** In [laboratory measurements of snow](snow-angle/Results.md) at 700 nm, all nine complete angular sweeps passed the [within-view tests](joint-shape/Results.md) at 1% error per reading. But a [pair of viewing angles](cross-view/Results.md) exposed a limitation. At the nominal directions, no mixture of the specified flat GGX lobes and constant diffuse reflection could match both readings within 5% for any of the three specimens.

This conclusion depends on the detector. Inside a 2.05° half-angle, [unrestricted angular weights](receiver/Results.md) allow all three pairs to fit at 5%. If the [mean ray points along each nominal axis](centroid/Results.md), all three again exclude the model. Even the closest specimen requires more than 5.44% adjustment to at least one reading. Allowing a mean displacement of one tenth of the tangent radius leaves that specimen unresolved. The true detector response is unknown. This retrospective check constrains one reflection law. It does not compare learned and conventional shading on real snow.

A [separate orientation test](normal-tilt/Results.md) kept the point rays fixed and allowed a single normal shared across both cameras to tilt by up to 2°. At 5% tolerance all three pairs became compatible with the specified family. At 1% all three remained excluded. At 2% every decision remained unresolved. This permissive test allows extreme reflectance parameters. It cannot estimate the specimen tilt or establish a fit to other directions.

With [height-correlated Smith masking](receiver/Smith.md), the nominal and centred-detector comparisons still exclude all three specimens at 5%. The unrestricted detector and the tilted normal still allow all three pairs to fit. The two constructions use the same readings and cannot tell us which effect occurred in the laboratory.

A [three-band frost test](frost-line/Results.md) shows why zero spread needs a separate check. We asked if each laboratory record could be explained by a scalar blend of two fixed spectra. All six records rejected the blend even at twice the reported standard deviation. Each ended with several zero spreads that forced an exact fit to noncollinear points. Restricting the comparison to the 286 of 346 visits with strictly positive spreads allowed all six blends at one standard deviation. This changes the time range as well as the constraint. Neither result identifies a physical frost law or validates shading normals.

Keeping all visits and [allowing a minimum absolute tolerance](frost-line/FloorResults.md) gave another result. In one file all three two-band projections could fit at the same tolerance even though no line fit the three bands together. The pairwise fits could share a direction. They could not share a full three-dimensional line. A material controlled by one linear blend therefore needs a joint test across bands.

In the [same six laboratory records](frost-line/OrderResults.md), the shared blend could rise and then fall once in each file. At the first accepted tolerance for each file, requiring one common blend retained 31 of the 60 peak positions that the three bands allowed separately. At a common floor of 0.02 both tests allowed the same 76 positions. Only eight of 346 visits repeated a reported mean temperature within their file. The records cannot establish whether a peak in the blend tracked the thickest frost.

### Rainfall history and soil measurements

In a [repeated rainfall experiment](rainfall-memory/Results.md), the last five events each delivered 20 mm. For each of nine soil groups, we allowed three fixed predictions of surface height standard deviation, one for each possible tray, with free reassignment at every observation. The smallest achievable worst discrepancy ranged from 0.095 to 1.045 mm. Three predictions fit the surface area ratio exactly in three groups. These are bounds on recorded relief. Measurement uncertainty, elapsed time and accumulated dose prevent a causal interpretation of order.

In a [retrospective transfer test](rainfall-memory/Transfer.md), we kept one early survey and added the average change observed in two other textures under the same preparation and rain schedule. Across 27 targets two to four events later, mean absolute error in height standard deviation was 0.576 mm, against 0.772 mm using the other textures' mean directly and 1.283 mm keeping the survey unchanged. Only one of three held textures improved against both controls. Refreshing the survey one event before each target reduced mean error to 0.188 mm but worsened eight predictions. One early transfer predicted an impossible surface area ratio below one. The donor trajectories include the target event. This tests transfer under a known schedule.

A [geometric interpretation of those same surveys](rainfall-memory/Normals.md) connects relief to the loss from simplifying a normal map. For a height field with area ratio T, the integrated squared distance from each geometric unit normal to vertical, divided by horizontal area, is 2(T − 1). The published T errors therefore determine the corresponding errors in predicting that cost. Even a perfect prediction cannot tell whether a ridge became a trough. In a constructed pair the distribution of normals stays the same while their mean squared change at fixed sites goes from 0 to 1.44.

A [soil study](soil-colour/Results.md) illustrates how hard it can be to test whether an extra state variable helps. We grouped 679 mean spectra of one sample by the moisture reported at 2 cm depth. We allowed each group its own spectral shape and each observation an arbitrary brightness. At 470, 550 and 650 nm, 2 of 127 groups with repeated readings required more than 5% relative error in at least one band. Adding temperature reduced the required tolerance below 0.4% but left just five pairs. In a [retrospective comparison](repeat-support/Results.md) preserving the number of pairs at each moisture reading, all three possible partitions tied. The pair setting the worst error was unavoidable. This score cannot show whether temperature helps predict the spectrum.
