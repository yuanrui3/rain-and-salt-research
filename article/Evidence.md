# Which comparison answers your question?

A pond freezes, a windshield clears and a wet footprint dries. Each experiment changes one part of the problem. The [working paper](../PAPER.md) asks whether a simulator keeps the effect of an earlier event when time advances differently between visits. The checks below use **synthetic references**. They measure errors in state and shading or count the records needed to answer a specified question. None establishes what a player can see.

[Follow one pond through a return visit](ReturnVisit.md) to see when a difference in stored heat reaches the coverage byte, the mask and finally the material.

[What does the decoder get for free?](ReadingMetadata.md) The same surface and the same save can yield different answers when gain or clock information changes.

## 1. Does a steadier ice prediction give steadier shading?

**It did not in the pond comparison.** Take the predicted thickness after a wet interval followed by a dry one and subtract the thickness after the opposite order. Move an intermediate update without changing the physical weather. The change in that difference is drift. A simulator that always forgets the order has zero drift, so we also measure accuracy against the same reference for both schedules.

Across [164 previously examined storm pairs](../penalties/Plan.md), increasing one training penalty reduced thickness drift by 7.9%. With eight-bit frost, drift in roughness rose by 16.5% and drift in normals rose by 18.1%. The higher weight also gave 5.09 times the uncorrected solver’s mean absolute error in the thickness difference.

![The higher weight reduced thickness drift but increased shading drift. The uncorrected solver had lower drift and error on all six measures.](response.svg)

**What carries over to other inputs?** The [order argument](DriftOrder.md) gives a condition for preserving every ranking when inputs can vary freely. A [one-code test](DriftOrderStorage.md) probes the fixed material and its storage precision. The storm counts above describe the inspected histories. Cross-fitting keeps a pair out of its own fit but cannot establish how often the same pattern occurs on new weather.

Where does the memory live? In this test, the weather simulator supplies frost and the reference supplies ice coverage. The [material recomputes the shading](../normal-geometry/test_frame.py) at fixed locations. It carries no direction from the last visit. When each prediction instead [supplied its own ice coverage](../coverage/Results.md), both pooled shading drifts still rose. The normal ranking [reversed on one storm pair](../coverage/PairResults.md).

**What changed when the score improved?** In a [check on the uncorrected solver](ReferenceBridge.md), we held the forecast and its coverage fixed. We used the continuous solution of the same equations as the physical reference. Switching only the reference material from analytic to neural reduced the mean error in normal contrast from 76.29 to 36.64 millionths. The smaller score measures agreement when both sides use the same material. The ice forecast stayed identical.

The comparison also supplied a finely computed state at the start of the skip. A [separate solver test](../inheritance/Results.md) relaxed that assumption. Refining the earlier weather reduced the thickness error in the contrast more than refining the skip alone. This [held after removing any 20 pairs](../inheritance/Omissions.md) at the hourly coarse setting.

What must a time skip preserve? In a separate [synthetic frost test](../inheritance/QuietOrder.md), two weather sequences shared every transition count and both endpoints. The two starting states produced different bytes at three readings under one sequence and ten under the other. Their bytes agreed at the end of both sequences.

For a known cell on a grid with 12 fractional bits, [971 classes](../inheritance/QuietFuture.md) preserve every future byte under either allowed goal. An [implementation](../inheritance/QuietCodec.md) saves space at 65,536 cells but costs extra at 4,096. Encoding the weather block for arbitrary starts still takes all 17 bits in a fixed-length index. These guarantees cover a single code interval and exclude physical state recovery.

How much survives a different encoding or weather law? [Packing 64 cells together](../inheritance/QuietRadix.md) reduces the binary example’s saving from 20,690 to 13,138 bytes at 65,536 sites, including the transition table. With [five evenly spaced goals](../inheritance/QuietGoals.md), 1,297 state classes suffice. [Moving the three interior goals](../inheritance/QuietAlignment.md) up by two grid units makes all 4,097 starts distinguishable. These are worst-case guarantees over allowed continuations. Under [independent uniform goals](../inheritance/QuietRisk.md) after the two-unit shift, a uniformly chosen adjacent pair previously merged by the aligned partition has only a 0.0873% chance of displaying different bytes within nine steps.

Only 12 of 164 pairs showed all three drift changes together. The aggregate directions survived every single-pair deletion from scoring alone. When we [also refitted without that pair](../deletion/Results.md), at least one shading comparison reversed in 38 of 164 deletions. Each deletion reused most of the same storms. See §3.1.

In [32 alternative assignments of the same storms to training folds](../fold-choice/Results.md), thickness drift fell every time. With eight-bit frost, both shading drifts rose in 18 assignments and fell in 14. These assignments reuse every pair.

## 2. When does a longer record help?

On the windshield, the forecast inputs also affected how consistently we could rank two materials. With replay states, the lookup table won under [every pairing of four surface patterns with four sampling grids](../availability/FullCross.md). With forecast states, each material won on some pairings. We compared errors in the shaded response to defrost after reversing the weather order. Across three surface weightings, [changing the scoring target](../availability/CrossOffset.md) changed which material won in 16 of 24 forecast comparisons. The network sometimes came closer to replay by offsetting a forecast error.

In [96 development storms](../development/README.md), a physical estimator inferred wind exposure from one reading or three hourly readings. With wind, the three readings reduced mean absolute error in final thickness by 67.37% and in the weather-order difference by 11.95%. The two versions tied in calm air. Both used 4,096 possible exposures and the continuous reference.

Why such different gains? About 99% of the reduction in endpoint error came from errors shared by the two weather histories. Subtraction already removes that part. The endpoint uncertainty interval cannot establish the precision of the smaller gain. See [the decomposition](../development/Shared.md) and §3.2.

Can a better image tell us which exposure preserves the effect of weather order? In a [synthetic camera comparison](../acquisition/Proxy.md), the 90- and 120-second exposures ended at the same instant. For six of 12 weather pairs, the exposure with smaller pooled image error at that instant gave a worse estimate of how the weather effect changed across update schedules. When we compared each camera with its own continuous exposure average, the rankings disagreed on five pairs. Both materials used the same 12 pairs.

Could a small calibration error change which exposure wins at closing time? One pair tied. For each of the other 11, [some pattern of gains within 0.1% of unity](../acquisition/WindowGain.md) could reverse the interaction ranking. Requiring [one pattern across all pairs](../acquisition/SharedWindow.md) reduced the maximum to six. The same four gains reversed those six for both materials. This is a sensitivity bound on synthetic images.

What if one lighting sweep is lost in just one of the four histories and schedules? In a [separate synthetic replay](../acquisition/SweepMissing.md), we either kept every available reading or removed the corresponding sweep from the other three branches. With continuous frost, matching the losses lowered the worst error for all 78 designs but raised the error in half the individual cases. With eight-bit frost at full offsets, matching made all 192 cases worse for the 12 designs that [sampled every lamp at every time](../acquisition/SweepSlots.md). Both materials showed this pattern on the same weather pair. A [time-weighted average](../acquisition/SweepRepair.md) beat both rules in all 1,248 continuous cases per material and speed. It lost to the available-data average in 426 of 1,248 neural cases with eight-bit frost at full offsets.

[Shared measurement errors](../acquisition/SweepNoise.md) can cancel in a signed contrast. We derived [weights for all four branches](../acquisition/SweepJoint.md) that preserve the target time for a linear response and minimize variance under a specified noise ratio. In the full-offset neural example, weights designed for equal private and shared noise reduced the maximum noiseless RMS error from 2.879 to 1.991 millionths with continuous frost. With byte frost the maximum stayed at 522.685 millionths to this precision. These results use hypothetical noise and a single simulated pair.

Does the setting chosen on that pair [transfer to other event durations](../acquisition/SweepTransfer.md)? We measured [worst regret](../acquisition/SweepRobust.md), the largest excess mean squared error over the best setting for each possible share of common noise. With byte frost the transferred setting lost to both fixed alternatives on 10 of 12 pairs. With continuous frost it beat the variance-only rule on 7 pairs and the equal-component rule on all 12. The analytic and neural materials gave the same comparisons. These durations come from one synthetic family.

A [different calibration](../acquisition/SweepBracket.md) used all four off-center images for each condition. It assumed the target intensity lay between the two inner readings. The calibrated choice beat the variance-only rule on nine of 12 byte pairs per material, tied once and lost twice. The interval assumption failed in three continuous cases including one control. An [exact decomposition](../acquisition/SweepCurvature.md) shows why the missing target can affect the preferred weight even after averaging over losses.

## 3. Does a more accurate prediction get the direction of an action right?

[What should a save remember before a future action?](PulseTiming.md) A pond example separates the effect of a melting rule from the precision of the saved heat and the clock.

On [512 windshield nights](../chronology/README.md) we measured how reversing weather order changed the difference in frost between idling with automatic defrost and parking. With the two-second reference, adding a four-bit frost reading reduced mean absolute error in this interaction from 0.3014 to 0.1906. But on the 508 nights with a resolved sign, it recovered 14 negative signs and lost 21 positive ones.

| With the same weather and order information | Correct signs | Accuracy with equal weight per sign |
|---|---:|---:|
| Without the reading | 486 of 508 | 50.00% |
| With the reading | 479 of 508 | 79.66% |

Balanced accuracy averages the fractions correct within the positive and negative groups. Only 22 resolved nights had a negative sign. A zero prediction counts as a miss on a resolved night. All 512 nights contributed to the error calculation. The weather and order inputs already identified the whole sequence, so this gain is specific to the tested predictor. See [the sign comparison](../chronology/Accuracy.md) and §3.3.

### Can geometry reverse the benefit of saving weather order?

Consider the 121 synthetic nights where opposite weather histories produced the same frost byte in the two-second replay. We traded one frost bit for a correct order flag. We then compared the predicted change in the surface normal after idling versus parking, using neural shading and analytic targets.

The gain below is the reduction in mean squared error after projecting that change onto an axis. Values are in millionths. Positive favours keeping the order flag.

| Which axes are allowed? | Worst gain |
|---|---:|
| [One shared direction in local coordinates](../memory/DirectionalResults.md) | 0.810 |
| [One world direction across a cylindrical patch](../memory/BendResults.md), allowing bends from −180° to 180° | 0.792 to 0.794 |
| [A separate direction at each registered site](../memory/SiteResults.md) | −0.076 |

The reversal occurred only in the last of these three comparisons. The last row permits abrupt changes between neighbouring sites. These projections do not include shadowing or the way a surface stops receiving direct light when it turns away.

### Does the advantage survive when the light moves behind a surface?

Keep the same 121 pairs and neural predictions. Fix the bend at 90° and sweep a single lamp from horizon to horizon in the plane of curvature. At each endpoint, set negative illumination to zero before subtracting parked from idling. The [average gain](../memory/ArcResults.md) falls from 56.838 to 43.419 millionths of squared response error.

The [smallest clamped gain](../memory/WorstLampResults.md) is 22.413 millionths near −2.994°. At that angle all endpoints face the lamp, so the linear and clamped gains agree there. An [independent calculation](../memory/audit_lamp.py) checks this interior minimum. The full sweep also checks the horizon regions where clamping matters.

The cylinder row above searches over all bends and all world directions. The lamp test fixes one bend and one plane. Comparing their minima cannot isolate the effect of clamping. The paired averages use the same angles and geometry for both calculations. Neither test includes occlusion or reflections.

## 4. Can we detect a mark without knowing which material is better?

**Yes, in one simulated stamp.** At eight seconds, a neural material and a fitted table both had lower mean squared error in the stamp response than a model that predicted no change. This held for roughness and normals over 165 interior sites when the reference moved by up to 2.5 mm per axis. We applied the same translation to both branches and both methods.

On either channel considered separately, the ordering of the two materials depended on that translation. Detecting the effect required less precise registration than choosing a winner. See [the translation test](../shift/Plan.md) and §3.4.

Even knowing the horizontal and vertical error distributions and their correlation can leave the ranking uncertain. With the same uniform marginals, [two distributions with zero correlation](../registration-law/ZeroCov.md) gave the network four-way win rates of 0% and 48.05%. A four-way win requires smaller error on both channels at both eight and twelve seconds. [Bounding the joint density](../registration-law/CovRefine.md) limits how far these probabilities can move from independence.

**Which sites count?** At 12 seconds in a [separate order comparison](ReaderAction.md), 17 sites carried film only when the wash came first. Restricting the score to sites wet in both orders excluded 45.66% of the summed normal distances. This is the response to changing the order of events. It measures neither prediction error nor visibility.

**Which sites match?** From 8 to 10 seconds, roughness contrast fell at 41 of 110 retained sites and rose at none. Deliberately assigning [38 late observations to adjacent sites](../support/JoinBounds.md) gave 21 increases and 20 decreases without changing the mean or any absolute thickness contrast. The assignment was chosen to maximize increases. It gives no frequency estimate for real tracking errors.

## 5. How many drying histories should we retain?

On the same simulated surface, different drying histories could explain the same readings. We compared averaging the responses at the two extreme feasible histories with using the feasible history nearest the middle. After one further second of drying, averaging reduced worst-case error in the change of the normal with the analytic material and increased it with the neural material at all 13 primary probe positions. Those positions represented just four distinct sets of histories. We used the analytic material as the reference in both comparisons.

The largest neural increase was below one millionth in RMS vector distance. This comparison concerns a particular use of memory. It does not establish a visible cost or a minimum storage requirement. See [the analytic comparison](../contact/ContinuationResults.md), [the fitted comparison](../contact/TransferResults.md) and §3.5.

### How long must the saved difference remain useful?

In a [separate integer model](../contact/BudgetContrast.md), each tick adds one, subtracts one or leaves the depth unchanged, with limits of 0 and 255. We record 16 ticks. After saving, a reader can specify any two initial depths and ask for their final difference. The reader knows both the recorded length and the number of future ticks allowed.

| What the reader may ask | Distinct records needed | Minimum bits |
|---|---:|---:|
| Difference immediately after the recorded sequence | 108 | 7 |
| Difference after up to four more shared ticks | 511 | 9 |
| Difference after up to five more shared ticks | 525 | 10 |

These are fixed-width costs for describing a sequence’s effect across all allowed queries. The [numerical contact pilot](../contact/PilotResults.md) tested a different question. Sustained clearance began at tick 1507. The smaller queue dropped its record at tick 2700. The model explicitly retained the indentation through tick 3999. Each tick lasted one millisecond. No image was rendered. The pilot measured neither a recovery rate nor the storage cost of a game.

Can an apparent end to a contact effect survive calibration drift? In a [separate synthetic test](../contact/ContactSlewDecision.md), 28 decisions identifying a last resolved second or no resolution were unique with fixed offsets. None remained unique when the contrast offset could change by 1 µm/s. [Extra calibration readings](../contact/ContactSlewRobust.md) helped under specific bounds. A true offset of zero and a sensor reporting zero gave different guarantees. These limits were invented for the test.

Would a second camera help? In a [synthetic example](../observability/Opposed.md) with two opposed views, a flat surface could mimic the projected indentation if the views were aligned separately. Requiring one translation for both views ruled out that explanation with 25 µm of vertical uncertainty. Allowing 50 µm brought it back. So did keeping the 25 µm limit and allowing each camera to turn inward or outward by up to 1.83 arcseconds in opposite directions.

A reader who [knows both initial depths before saving](../contact/FixedPair.md) can use a smaller record. With 16 past ticks and up to five future ticks, starting depths 128 and 127 always give a difference of one. The same initial difference at depths 1 and 0 needs three bits to answer all the allowed questions. The worst case over all starts needs seven bits, excluding the shared starting depths and decoder.

Knowing the depth difference does not determine the [roughness difference](../contact/Interior.md). In the eight-bit neural example, two common displacements give identical current answers at 15 sites. [Only site 13 separates them](../contact/Fault.md). This is a test on rounded synthetic values with a shared update history. A [six-site choice](../contact/PanelTransfer.md) that worked across paths spanning two units with one fixed missing location failed that test on three other synthetic surfaces. [Changing which site is lost](Readings.md) can break the guarantee on the original surface too.

### Why can one extra channel matter?

Consider two possible past shifts, −15 and +15, on synthetic surface 102. Start at offset zero and move down twice. Each column below shows the signed difference of rounded material components at depths 128 and 127 after applying the shift and motion to both depths.

![Normal x at site 0 and roughness at site 15 distinguish the shifts on the first visit. On the second visit all readings match. On the third, only roughness at site 4 differs.](../contact/panel.svg)

**Two differences at the same visit protect against one missing site when they occur at distinct sites.** Without normal x, losing site 15 at the start and site 4 at the end hides every distinction. The middle visit adds no information about this pair.

This example separates one pair. For [all 132 phase and shift combinations](../contact/PanelFrontier.md), ten signed readings at eight sites suffice even when the surface label is hidden. A ninth site allows nine roughness readings alone. This is a comparison of exact material values. It does not tell us whether a person could see the differences.

## Which record can check a location?

If the reference is the exact input to a deterministic compressor, [reproducing its stored bytes](../hodge/Replay.md) can expose a location error. A sensor reading can disagree with a prediction precisely where the prediction fails. Keep independent observations and [check timing, location, support and quantity](../PROTOCOL.md) before scoring.

When comparing storage, [count the texture blocks in the intended layout](../hodge/Storage.md). A 214-byte patch looks 106 bytes smaller than an individually padded BC5 rectangle but only seven bytes smaller than the average in a tightly packed atlas. These counts alone say nothing about equal visual quality.

[How the sample counts overlap](../DATA.md#what-counts-as-a-separate-example) · [Check this guide against the archived results](test_evidence_guide.py)
