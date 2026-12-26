# What should a pond remember when you leave?

Two ponds look identical at the save. One spent an hour at 3 °C and then an hour at 8 °C. The other experienced the same temperatures in reverse. Both are liquid. Both now face two hours at −3 °C. Saving the same appearance for both ponds loses a fact that matters when the player returns. The pond that warmed last still holds more heat.

![A coverage byte first appears after 63 minutes for the pond warmed last and 51 minutes for the other. Resetting stored heat to zero gives 3 minutes 10 seconds.](restart.svg)

## From the first ice to a change in shading

The table follows the [continuous simulation](RestartResults.md) every ten seconds. Times are minutes and seconds after the save. The last column requires both a positive coverage mask and a positive frost byte. Until then the [registered material](RestartMaterialResults.md) returns its base surface.

| First warm hour | First ice | First coverage byte | Positive mask | Active byte material |
|---|---:|---:|---:|---:|
| 3 °C | 59:50 | 63:00 | 74:40 | 78:50 |
| 8 °C | 47:50 | 51:00 | 62:50 | 66:50 |
| Heat reset to zero | 0:10 | 3:10 | 15:00 | 19:00 |

A viewer returning after 70 minutes would encounter one active material and one base surface in this simulation. We have measured a numerical difference in the normals and roughness. Whether a viewer could tell the two apart would depend on the lighting, camera and display.

## Storage, average error and peak error

![The packed single-heat table has the smallest RMS and the largest peak in both channels. Four-bit weights use 130,384 bytes and the packed table uses 138,763 bytes.](../return-risk/tradeoff.svg)

The [weighted displays](../return-risk/Results.md) use a coarser partition than the [packed single heat](../ordered-save/Results.md). The plot substitutes the verified packed size for the original table because decoding recovered every byte. The original eligibility test still uses the uncompressed ceiling of 245,780 bytes.

For weights reconstructed on demand, [counting work including both endpoints](../quantile-replay/Accounting.md) gives two different estimates. A complete history per start and an individual symbol per query have different costs. The storage chart assumes the weights are already available.

The figure keeps the two-byte cell layout fixed. A separate [32-cell packing example](../phase-blocks/README.md) stores those same ranks in 45 to 63 bytes per block depending on the table and the mixture of phases. When every block is mixed, fixed-length blocks avoid the cost of a separate index.

## How much information is enough?

Three questions lead to different storage decisions.

* **When will coverage first register?** With a fixed future and observation clock, [aligning bins to the sampling grid](AlignedClock.md) can preserve the exact observation index. A weather change can invalidate this prediction.
* **Can two bytes reproduce the two example histories closely?** Yes for the tested material. [Saving liquid heat](HeatMaterialResults.md) in the spare codes changed the byte-frost output above the numerical threshold at one of 1,442 observations. The decoder, geometry and shared parameters are outside the two-byte record.
* **Can two bytes preserve every sampled input exactly?** No for the full initial heat interval. There are [95,333 distinct sequences](TraceCapacityResults.md) of coverage and frost bytes under this single forecast. A fixed two-byte record has 65,536 patterns. Even assigning all of them to liquid would leave some sequences indistinguishable.

**What if we ignore input changes that leave the same material?** [Grouping equivalent inputs](EffectiveTraceResults.md) reduced the count to 86,748 sequences. Both implementations distinguished every remaining representative numerically. Exact storage still needs 17 bits for this fixed forecast.

**What if we only look every 20 seconds?** With the [observation schedule](CadenceResults.md) fixed in advance, the grouped sequences fit the liquid allocation at either offset. The original bytes still needed more records. If the player can visit at either offset without deciding beforehand, both sets of observations must survive together.

![At 20 seconds the maximum grouped count is 43,539 and the raw count is 47,842, on opposite sides of the 45,247-code budget.](cadence.svg)

**What if we allow one timestamp to differ?** A [forecast-specific table](RadiusResults.md) needs only 28,916 grouped records to preserve at least 720 of 721 observations for every initial heat. It can assign each group of three consecutive sequences to the middle sequence. The table itself costs extra space, and one mismatch could still be noticeable.

**What if the encoder only knows the current heat?** We tried the [same uniform heat bins](../heat-replay/Results.md) over the entire heat interval. On 66.37% of its length, every grouped observation matched. At the worst starting heats, eight observations differed. This explains how a near-perfect replay on two examples can coexist with a weaker worst-case result. The experiment does not show that all encoders without a forecast must perform this way.

**Can a save handle several possible forecasts?** In a [test with three air temperatures](../forecast-branch/Results.md), a single saved heat could guarantee at most two differences out of 721 for every forecast. Guaranteeing at most one difference was impossible within the liquid code budget, even with a decoder free to predict an arbitrary sequence.

**Does that guarantee survive a finite lookup table?** [Rounding the table](../finite-save/README.md) to 48 bits per entry let a third difference appear over a tiny range of starting heats. The lookup boundary determined which record was restored there. Rounding only the reconstructed heats to the same precision kept the original guarantee. The largest shading errors were unchanged to the reported precision.

**Can the table be designed for its actual storage precision?** Yes. The [grid-constrained construction](../grid-cover/README.md) met the two-observation guarantee with a 245,780-byte shared table and two bytes per cell. Rounding the old table to 48 bits per entry used 326,598 bytes and missed the guarantee. Both designs assume the input heat is available exactly when selecting a record.

**What happens at the worst instant?** A count of changed timestamps gives every difference the same weight. A [separate comparison](../shading-floor/Results.md) measures how far a restored normal turns and how far roughness moves. If a storage cell straddles a material change, the decoder has to represent both sides of the change with one heat. The [worked example](../shading-floor/README.md) shows why averaging those appearances may give a surface the simulation never produces.

**Can we make the worst error smaller?** [Running both endpoints](../endpoint-replay/Results.md) and blending their surfaces nearly halved the largest normal and roughness errors. The shared table fell from 245,780 to 8,868 bytes. But in one −3 °C case the blended surface differed from the target at 88 observations. Saving one heat had guaranteed at most two changed observations. The blend also gives no unique heat to use if the player intervenes.

**Can we save space and still restore one heat?** Yes. [Alternating the table columns](../ordered-save/README.md) and packing the ordered integers reduced storage from 245,780 to 138,763 bytes. Decoding recovered every original decision. Loading an expanded copy can still require the original memory.

**What if I come back between ticks?** Even when two replays cover every sampled target, another target can appear [between observations](../free-clock/README.md). Covering every return time during two hours took 8,082 records and 32,324 shared bytes under the same one-change rule. The result assumes constant cooling.

**Are extra weights worth storing?** One bit per changed observation improved both averages over equal weights. No tested width beat the single-heat table on average in either channel. Use the [two-history display](../return-risk/Results.md) when limiting the largest shading error matters most. Keep a single heat when a later action needs one consistent state.

**Can we omit the stored weights?** Yes, on the certified observation grid. For four bits, grouping times by heat required 97,433 interior heats compared with 99,810 for a full grid. Including the 9,595,068 endpoint observations common to both methods, the total number of individual symbol evaluations fell by 20.2% at four bits and 83.9% at eight bits. These [query counts](../quantile-replay/Results.md) do not predict frame time. For a single restored state, the [median heat](../median-replay/README.md) needs only one replay and gives up the blended display’s peak guarantee.

**What changes if we restore one heat?** With the same 8,868 shared bytes and two bytes per cell, [replaying the midpoint](../median-replay/Results.md) gives one simulated history per forecast. For normals, the median beat only the equal blend. For roughness, the median beat only the equal blend. Those comparisons use pooled RMS. The largest error in each channel was about twice the equal blend’s. An exact midpoint can take [one more bit](../median-replay/IntegerMidpoints.md) than either endpoint. Rounding it can select a different history.

**Can the player change the heat after loading?** A shared table fits both choices with two bytes per saved cell. On the original 2,218 intervals, the separate and paired tests found 1,690 and 24,968 violating combinations of interval and key, respectively. The [paired test](../heat-action/Results.md) counts changes in the two outcomes together. A violation can leave their visible difference unchanged. The test covers one pulse immediately after loading.

**Do more choices always cost more per block?** The original and separate-action tables both fit 32 ranks in 58 bytes with fixed widths. The paired-action table needs 60. A [byte accounting and prefix code](../heat-action/ActionBlocks.md) separates shared costs from per-block costs and explains why the shortest individual phase codes can conflict. For 1,048,576 cells in the separate-action layout, [indexing the variable widths](../heat-action/IndexedActions.md) costs 4,862 bytes. The index pays for itself only if enough blocks contain exclusively liquid cells.

The [first failing interval](../heat-action/FirstChanges.md) shows how the two tests differ. At one observation time, the pulsed and unmodified trajectories take turns changing their material inputs.

One practical distinction is whether saving also replaces the live state. [Reloading rounded heat every ten seconds](ContinuousSaveResults.md) moved the first coverage observation on about 1.50% of the initial heat interval. Rounding once moved it on about 0.25%. These fractions describe a mathematical interval. Gameplay frequencies remain unknown.

This example uses a synthetic cell with zero initial rime and a known cooling law. It does not measure storage cost or image quality in a game engine.
