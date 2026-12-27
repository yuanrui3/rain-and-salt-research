# Data and provenance

The model comparisons use simulated weather, synthetic surface coordinates and numerical reference labels. They require no location records, private footage, engine installation or live weather service. No natural ice measurements enter the models or their accuracy scores.

The [Lake Tarfala timing audit](observability/Tarfala.md) uses frame numbers, dates and the nominal cadence from the [Kirchner et al. (2025) catalogue](https://doi.org/10.17043/tarfala-kirchner-2025-ice-on-2023-1), version 1, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The audit lists attribution and transformations. No camera frames were used or distributed.

The separate [snow core audit](interaction/Cores.md) uses [12 pairs of measured reflectances](interaction/cores.csv) to check what changes when core identifiers are lost. The CSV adapts Table 1 of J.-C. Gallet, F. Domine and M. Dumont, [Measuring the specific surface area of wet snow using 1310 nm reflectance](https://doi.org/10.5194/tc-8-1139-2014), © Authors 2014, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). We retained numeric core suffixes, heating duration in minutes and both endpoint readings and their printed difference in units of 0.0001. The [protocol](interaction/Pairing.md) explains the reassignment and the distinction between printed and recomputed differences.

The [snow angular comparison](snow-angle/Results.md) reports derived bounds for three laboratory specimens from [Dumont et al. (2021), PANGAEA 935028](https://doi.org/10.1594/PANGAEA.935028), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Full credit, selection and changes are in the report. Regenerating the bounds requires the three original optical files. The offline package checks the derived scores and counts. The [compression comparison](snow-code/Results.md) uses the same nine complete 700 nm sweeps and reports feasibility, payload sizes and maximum relative errors. The [half-precision search](snow-code/LatticeResults.md) reuses these same inputs and reports decisions, iterations and errors.

The [soil colour audit](soil-colour/Results.md) uses derived group statistics from Felix M. Riese and Sina Keller, [Hyperspectral benchmark dataset on soil moisture](https://doi.org/10.5281/zenodo.1227836), 2018. The [pinned source](https://github.com/felixriese/hyperspectral-soilmoisture-dataset/blob/c6710683a9b0802bd2e89b6beb910a71205be428/README.md) specifies [CC BY 4.0](https://github.com/felixriese/hyperspectral-soilmoisture-dataset/blob/c6710683a9b0802bd2e89b6beb910a71205be428/LICENSE). We selected three camera bands, grouped observations by sensor readings and computed ratios, products and bounds. The original table is required to regenerate those statistics. The offline suite checks the published summaries without a download. The [follow-up](repeat-support/Results.md) uses the same records and reports a histogram of valid pairs and disjoint pair choices at three thresholds.

The [linear blend test](frost-line/Results.md) adapts the reported time support and three-band means and spreads in [Spadaccia, Patty, Thomas and Pommerol (2023), version 1](https://doi.org/10.5281/zenodo.7681502), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We publish file hashes and derived decisions. The offline tests use synthetic boxes and verify archived counts. Repeating the measured comparison requires the six unchanged text files. The source does not identify the replicate count contributing to each individual zero spread. The [tolerance comparison](frost-line/FloorResults.md) uses all 346 time records in the same files to compute bounds on a common spectral blend. The diagram shows derived feasibility thresholds. The [order analysis](frost-line/OrderResults.md) also reads the recorded times and reported mean temperatures. We retain exact decimal ties within each file. No thickness observations enter these comparisons.

The [rainfall fit bounds](rainfall-memory/Results.md) and [survey transfer errors](rainfall-memory/Transfer.md) derive from [Herodowicz-Mleczak et al. (2022), version 1](https://doi.org/10.5281/zenodo.7074990), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We grouped distinct relief measurements at events 4–8, computed fit bounds and compared predictions across textures. Only derived aggregates are included. Regenerating them requires both original files.

The [tractor track audit](contact/Depths.md) uses selected depth columns and tire pressure labels from Poteko, Volk and Noack, [Table 3](https://doi.org/10.15150/lt.2023.3285), © Authors 2023, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [calculation](contact/track.py) rearranges the depth summaries by measurement method and converts them to millimetres. No individual trials are reconstructed.

The [repeated traffic study](traffic/README.md) adapts the 29 reported surface volumes and one missing entry from Ferenčík et al., [Table 9](https://doi.org/10.3390/f13070976), © 2022 the authors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We retained decimal precision, converted cubic metres to litres for arithmetic, graphed changes from each plot's baseline and computed minimum shape discrepancies.

The [survey comparison](traffic-spectrum/Results.md) adds the UAT visit schedule and paired summary statistics from §§2.3, 2.7, 2.8, 3.4 and Table 10 of [Ferenčík et al. (2022)](https://doi.org/10.3390/f13070976), © 2022 the authors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We converted volumes from cubic metres to litres and derived bounds on changes between surveys. The comparison assumes the twelve differences represent the twelve post-pass visits. The nine post-pass UAT entries in Table 9 do not identify the other three. The displayed graph uses derived bounds. The example histories are mathematical witnesses.

The [drying-rock review](staf/README.md) uses documentation, a ZIP directory count and the plain-text calibration guide. The [geometry audit](staf/Geometry.md) computes aggregate bounds from six lamp records in the original dome specification. The standard tests use invented coordinates. This repository includes no third-party rock data, calibration files or fits.

The [survey allocation check](surveys/README.md) uses aggregate counts derived from [Epple et al. (2026), Table 2](https://doi.org/10.5194/essd-18-1275-2026), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The optional source check reads a separately supplied workbook. The repository contains no original table, location list, imagery or point clouds. The runner requires exact integer counts.

The [dune inventory](dune/Directory.md) reports counts derived from the profile ZIP directory in [Conti, Splinter and Turner, Zenodo 15718380 v1](https://doi.org/10.5281/zenodo.15718380), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The archive is external. No profile values were used.

The [registration audit](dune/Registration.md) checks three additional members of that same archive, comprising its guide, a translation table and the text of the processing script. The numerical offsets and coverage flags are derived from those sources under the same attribution. No third-party code is included. The [comparison design](dune/Plan.md) is fixed before reading measured profiles.

The [first schema check](dune/Empty.md) stopped before scoring. The ZIP directory confirms both T05 line-3 entries have zero bytes. The amendment preserves T05 and T26 as separate missing cases. Only derived inventory counts and invented test fixtures are included for this check.

For the [amended comparison](dune/Results.md), we derived coverage counts, bounds and limiting labels from the processed measurements in [Conti, Splinter and Turner, Zenodo v1, archive 4.1](https://doi.org/10.5281/zenodo.15718380), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The release includes no coordinates. Offline reproduction checks the derived summaries. Recomputing the bounds requires the pinned external archive. The [coordinate screen](dune/Schema.md) cannot establish that every return came from sand.

The [support sensitivity analysis](dune/SupportResults.md) adds derived per-run deletion counts for the same profiles, under the same attribution. The [material trace analysis](observability/TraceResults.md) separately reuses only the 512 synthetic training nights and the two existing surface approximations.

The [drying surface check](drying/README.md) uses invented geometry and clocks in the offline runner. A separate optional metadata check reports aggregate counts for Columbia’s [clay archive](https://www1.cs.columbia.edu/CAVE/databases/tvbrdf/download.php). The reader ignores sample intensity values and fitted parameters. The original files are excluded. The offline runner tests parsing and checks the synthetic rank and allocation report exactly.

## When are the snow measurements available?

The [scan analysis](availability/Smoothing.md) and [capillary rise analysis](availability/Capillary.md) use published methods and catalogue descriptions. We did not use the experimental volumes, videos or hydraulic model files. In a forecast, count the time needed to register the scans and include every observation used to fit a parameter. A retention curve fitted to the final image is unavailable at the start of that column's experiment. For a transfer test, hold out entire specimens and report the acquisition times and sampled areas. The calculations here use invented labels and profiles. They test how missing information can affect a comparison.

## What counts as a separate example?

The pond, stamp and frost experiments reuse inputs across comparisons. A score row counts a calculation. The number of rows can be much larger than the number of simulated histories or surfaces.

| Comparison | Source examples | Repeated calculations |
|---|---|---|
| [Pond update timing](penalties/Plan.md) | 164 of 512 training pairs, selected by the common weather duration | Two histories and two schedules give 656 cells per method. Sixteen registered sites share the state of each cell. |
| [Storm deletions](deletion/Plan.md) | The same 164 pairs | Five channels for each omitted pair give 820 rows. Two different omissions share 162 of their 163 scored pairs. |
| [Predicted ice coverage](coverage/Results.md) | The same 164 pairs and fitted corrections | Mask source and renderer change. Physical predictions stay fixed. |
| [Stamp after another event](contact/ContinuationResults.md) | One film path, 260 constructed readings, 36 distinct feasible sets | Six events give 1,560 decisions. The [fitted comparison](contact/TransferResults.md) evaluates two materials on each, giving 3,120 decisions. |
| [Frost compression](texture/Results.md) | Eight 128 × 128 synthetic tiles, all from one equation | Five encodings share the same sixteen source levels. Each tile has fifteen intermediate levels for evaluation. |
| [Defrost replay](texture/InteractionResults.md) | The same eight tiles crossed with 512 previously inspected training nights | Each tile contributes 512 × 64 night-site pairs at each time step. The four endpoints share the same surface location. |
| [Block alignment](texture/OffsetResults.md) | The same eight tiles and nights, two-second replay only | In one grid the same 64 locations change position within blocks. In the other grid we sample 16 locations in each of 64 fixed blocks. |

The pond selection uses common durations of 24, 32, 40, 48 and 56 minutes, contributing 38, 33, 43, 25 and 25 pairs respectively. The four prediction folds contain 45, 42, 39 and 38 pairs. The two orders of each pair stay together. The [observation timing comparison](observations/Plan.md) also uses 56 pairs at 64 or 128 minutes for its one-versus-eight test. Those durations are disjoint from the 164-pair selection.

Among the 13 primary probe positions for the stamp, the same four feasible sets recur with multiplicities 5, 3, 1 and 4 from left to right. After one second of drying, the two-history rule improved on the one-history rule with the table shader at four positions, corresponding to two of the four sets. These are two summaries of the same comparison. Neither gives a frequency on new surfaces.

Grouping the 1,560 analytic decisions by event and exact feasible set leaves 216 groups. Separating the two fitted shaders gives 432 groups for the 3,120 fitted decisions. Within each group every archived output matches exactly, including numerical bounds. The groups still share the same surface and drying process. Counting each group once would change the weighting of the reported comparisons, so we retain the original scores.

Run `python -B article/test_units.py` for the [source checks](article/test_units.py). They use the training generator and the archived identifiers, branch order, fold assignments and intervals. They do not draw a new storm group or fit a model.

## Paired windshield histories

The separate [meltwater calculation](interaction/Carryover.md) uses four published ratios from the two flat brass controls in [Rahman (2013), Table 4.2](https://www.ideals.illinois.edu/items/45554/bitstreams/134940/data.pdf). It tests a conditional mass balance. No source files, imagery or experimental traces are distributed. No model uses these numbers for fitting or evaluation.

[pairs.jsonl](pairs.jsonl) and [finer.jsonl](finer.jsonl) contain matching histories, one JSON array per line. Each file has 1,536 rows. Each pair of consecutive rows shares an initial condition, two event blocks and a common ending. The first row places mild rain before freezing air. The second row swaps the first two blocks. Both branches then receive the same final weather.

```text
[pair_id, split, initial_glass_C, [event_1, event_2, ending], [reference, coarse]]
event     = [seconds, air_C, relative_humidity_percent, wind_mph, cloud_fraction, rain_mm_per_hour]
reference = [arrival, parked, idle]
coarse    = [arrival, parked, idle]
```

The scalar observation ranges from 0 to 1. It drives the appearance of frost on simulated glass. It has no direct units of ice mass, transparency or driving visibility. At arrival the simulation branches into two 180-second intervals with identical weather. One stays parked and the other idles under automatic defrost.

| Split | IDs | Pairs | Rain and cold duration per block |
|---|---|---:|---|
| train | 0–511 | 512 | 10–35 min |
| test | 512–639 | 128 | 10–35 min |
| longer | 640–767 | 128 | 36–55 min |

Final weather lasts 2–12 minutes. The original pane heat-balance simulator used 10-second reference steps in the first file and 2-second steps in the second. Coarse labels use identical 60-second steps. Both files are frozen exports. This release starts from those exports and reproduces the fits and comparisons. The original windshield simulator is outside the package. Keep each pair together when estimating uncertainty. The evaluation splits have been examined repeatedly and remain exploratory.

## Generated tasks

The [contact evidence cases](contact/Evidence.md) are invented four-branch records with integer micrometre measurements, one-second sampling and prescribed capacity events. The packet generator and the evidence checks share no engine input.

The [isolated numerical contact pilot](contact/PilotResults.md) used nonpublic solver inputs and logs. Four deterministic runs crossed two commands (hit and miss) with two queue capacities. The paired capacities check storage isolation. They supply no additional independent contacts. The [sparse sampling analysis](contact/SamplingResults.md) rereads those same histories at different offsets. The public [sampling tests](contact/test_sampling.py) and [periodic examples](contact/Aliasing.md) exercise the reader on invented data. They cannot reproduce the pilot’s force, timing or displacement measurements. The [article check](article/test_pair_text.py) checks the pilot paragraph against the published summary only.

The [bounded recovery calculation](contact/Budget.md) and its [future queries](contact/BudgetContrast.md) use invented unit changes and exact integer arithmetic. The counts describe possible functions of an unknown initial depth or pair of depths. They do not count observations or use pilot pressures. The [example check](contact/test_contrast_codec.py) verifies the guide’s three pilot times against the public summary. It does not replay the solver.

The [fixed starting pair](contact/FixedPair.md) uses the same invented rule and varies the ordered starting depths. Its 65,536 starts form a complete integer grid. None are independent physical observations.

The [changing-site comparison](contact/CohortResults.md) reuses the synthetic film at two of its nine times. Five methods and two channels yield ten comparisons on that single replay. The [individual coverage rankings](coverage/PairResults.md) reuse the same 164 storm pairs as the pooled analysis. The [coverage substitutions](coverage/SwitchResults.md) examine the one pair selected after seeing those rankings. Sixteen switch combinations give only two distinct coverage configurations. These analyses add no independent weather histories.

The [turntable test](motion/README.md) uses invented object coordinates, rotations and lamps. The multiview reference discussion uses documentation only. No benchmark files or fitted estimates entered the calculation.

The [lighting transfer](sensitivity/Lighting.md) reuses the 512 training pairs, 64 probes, earlier material calibration and twelve synthetic directions. Both numerical replays use their own targets. No new observed measurements were collected.

The [noise sensitivity experiment](sensitivity/README.md) reuses a single synthetic view from the drying tests. It computes deterministic contrasts under declared noise scales. No observations or calibration records go into those scales.

The [random lighting study](sampling/README.md) and [moment bounds](moments/README.md) reuse the 512 synthetic training nights, 64 registered sites and twelve directions from the [lighting comparison](sensitivity/Lighting.md). The only random quantity in the probability calculations is the assignment of lights. No new storms or measured viewing frequencies enter the bounds.

The [cancellation check](cancellation/README.md) reuses the WeatherFlag and Combined forecasts on the training pairs. Analytic, table and neural materials receive the same predicted states. The figure and both replay summaries derive from the signed interactions in the [report](cancellation/results.txt).

The [input controls](chronology/README.md) use the same forecast folds, exports, direction groups and registered material samples. Reversing the order flag during prediction leaves the observed state and all targets fixed. No additional weather trajectories were generated.

The [forecast comparison](forecast/README.md) uses only the 512 paired training nights in the two windshield exports. Folds exclude both orders and actions of each forecast pair. The fitted cuts from the earlier separation check are never inputs. The figure derives from the two-second scores.

The [arrival-code diagnostic](memory/Plan.md) uses only the 512 training pairs in each windshield export. It constructs binary bins for the arrival scalar and measures how much the later action response can differ within a paired bin. No new storms, learned weights or test data enter this calculation.

- [Material](materials/ice.py) uses four waves with surface-specific phase offsets and a synthetic target that depends on frost. Training uses 16 surface phases and six intensities. Evaluation uses four other phases and four intermediate intensities. They share one analytic family.
- [Pond](transition/rollout.py) generates 512 training and 128 development pairs using the [isolated cell equations](transition/cell.py). Heat is scaled in millimetres of ice equivalent. The appearance parameter called rime ranges from 0 to 1. This is a separate process from the windshield.
- [Loss checks](penalties/verify.py) use a four-cell basis and deterministic matrices with a duplicated feature. The [weather comparison](penalties/Plan.md) separately cross-fits six terminal corrections on the 164 preview pairs, without drawing new histories.
- The [input audit](penalties/Inputs.md) records a replay of those same pairs in memory. Deliberate faults affect copies only. The [rounding diagnostic](penalties/Packing.md) uses the same training states.
- [Subdivision](subdivision/Plan.md) reuses only the 512 training pond pairs and the original correction fit. The two schedules and both orders are matched within each storm. No new sampled groups enter this diagnostic.
- [Observation timing](observations/Plan.md) uses the same training pairs. Common durations select 164 pairs for equal call counts and 56 for the one versus eight comparison. All 1,024 branch starts enter the short-duration check. No new weather is sampled.
- [Wind shelter](shelter/check.py) evaluates 96 synthetic weather templates across 17 possible fixed wind exposures. It assumes knowledge of all other inputs. It uses idealized 8-bit observations of coverage, thickness and frost. Each template is a cluster.
- [Crossed comparison](coupled/README.md) uses the windshield intensity as a convenient scalar input to the analytic material. This deliberately tests error propagation in a controlled setting. It cannot predict physical pond appearance from a windshield reading.
- [Synthetic highlights](highlights/Plan.md) use analytic intensities at fixed sample positions. The 100 ranks and irregular clock are constructed. No source pixels, timestamps or lighting measurements were imported.
- [Directional lighting controls](relighting/Plan.md) use three constructed pairs and five known directions at one point. No measured material, camera or weather data entered this calculation.
- [Contact and omission](contact/Plan.md) reuse the artificial stamp and wash grid at nine times. The support diagram is a plot of the two integer film calculations. All material targets are synthetic.
- [Joint alignment areas](shared-shift/Results.md) reuse that synthetic grid and the original table and network. The two maps show shared displacements of the reference, with a 16× central crop for visibility. No camera error distribution is assumed.
- [Saving and restoring the film](restart/Plan.md) uses that same grid, a fixed removal schedule and three record policies. Early eviction and loss of state are injected separately. No saved game or real contact data enter this test.

## Wind exposure development fixture

The [96 input records](development/storms.jsonl) are complete synthetic storms from the same weather family as [training](shelter/check.py). Each line contains 62 numbers. The first two are the initial heat and rime. Six blocks of ten numbers follow. The first three are hourly forcing for the observation period. The remaining three specify the wet block, dry block and common tail. Each block stores offshore coordinate, duration in seconds, air temperature, water temperature, sun, cloud, wind, rain, relative humidity and frost forcing in [cell model order](transition/cell.py). The loader inserts no exposure into the input weather. At simulation time the cell receives the selected site exposure after the offshore coordinate.

The 16 development exposures are the midpoints of 16 equal bins on [0, 1]. The fit searches separate banks of 128 and 4,096 midpoints. No true site belongs to either bank or to the earlier training sites. The [reader](development/generator.py) loads the recorded values directly. The [scorer](development/score.py) validates the original input digest over array shapes and little-endian float64 values before scoring. This fixture contains no target labels or fitted estimates.

The [interpretation audit](development/Shared.md) uses only the rounded [development report](development/results.txt). Its two pairing examples are constructed residuals. No additional weather sequences or stored storm scores enter that calculation.

## Stored arrays and reproducibility

The two NumPy archives contain only arrays. Load them with `allow_pickle=False`. [Predictions](dynamics/predictions.npz) include row identifiers, split membership, reference intensities and model outputs. [Fitted parameters](materials/calibration.npz) include the two polynomial controls and the network weights. The [runner](reproduce.py) removes the copies of both archives in a temporary directory, refits the models, compares arrays, and then evaluates the released snapshots.

The reference reports preserve the original run. The public pond implementation uses NumPy in place of a compiled solver. The package compares numerical results with absolute tolerance 0.000002 and relative tolerance 0.00001. The search cost, two-second replay, exposure development, synthetic highlight, directional lighting, contact, restart, subdivision, observation timing and weather loss reports use a stricter absolute tolerance of 1.01 × 10⁻⁹ with zero relative tolerance. Individual checks can be tighter still. The file manifest controls the released inputs separately. Model fits can vary slightly across numerical libraries. No hardware performance claim follows from the wall time of this script.

For the [crossed material](materials/CrossResults.md) and [changing-site](contact/CohortResults.md) tables, the runner compares printed numbers with absolute tolerance 1.01 × 10⁻¹² and zero relative tolerance. The [coverage substitution table](coverage/SwitchResults.md) uses the equivalent 1.01 × 10⁻⁶ in its displayed units of millionths. The [pair counts](coverage/PairResults.md) must reproduce exactly. [Fault tests](article/test_report_precision.py) check that the runner rejects a changed sign, two shifted values and a changed count.
