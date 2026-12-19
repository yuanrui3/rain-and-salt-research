# Three readings improved the estimate when wind exposed local shelter

[Design](#design-and-reproduction) · [Training verification](preflight.py) · [Runner](score.py) · [Additional checks](checks.py)

**Development result · 18 December 2026.** In 96 fresh synthetic storms, three hourly ice readings reduced mean thickness error by 67.37% compared with a single reading when the wind was blowing. In still air both history lengths tied exactly. The physical fit with 128 candidate wind exposures passed all six development tolerances, including the two roughness tolerances left unresolved in training. Keep the 4,096-candidate fit as a reference. [Full results](results.txt).

## The history comparison

The [interpretation audit](Shared.md) shows that about 99% of the decrease in endpoint error came from the part that cancels when subtracting the two orders. It also explains why the endpoint interval cannot quantify uncertainty in the weather-order result.

Each observation provided three 8-bit channels of ice cover, thickness and frost. A physical parameter search inferred a hidden local exposure, then replayed both orders of the wet and dry weather blocks. The suffix forcing was the same between the windy and calm observation conditions. The table below uses the 4,096-candidate search for both history lengths. Both scoring references use the same initial states and observations. All intervals resample complete storms.

| Condition and reference | Last thickness MAE, mm | History thickness MAE, mm | Fixed at 0.5, mm | Last signed effect MAE, mm | History signed effect MAE, mm |
|---|---:|---:|---:|---:|---:|
| Wind, continuous | 0.015802703 | 0.005156158 | 0.076756023 | 0.001743947 | 0.001535617 |
| Wind, two seconds | 0.015804754 | 0.005159724 | 0.076756116 | 0.001743927 | 0.001536050 |
| Calm, continuous | 0.069540388 | 0.069540388 | 0.069540388 | 0.008684239 | 0.008684239 |
| Calm, two seconds | 0.069539161 | 0.069539161 | 0.069539161 | 0.008684904 | 0.008684904 |

With 4,096 candidates, the continuous windy comparison gave a history-minus-last thickness difference of −0.010646545 mm (95% paired percentile interval −0.018009630 to −0.005492892 mm). The reduction relative to fixed exposure was 0.071599865 mm. With the two-second replay of the same equations, both advantages remained positive. The exact-exposure continuous control had zero thickness and order error. The corresponding windy thickness discrepancy under two-second scoring was 0.000039110 mm.

At fixed surface coordinates, the windy history reduced gated neural roughness error from 0.000695353 to 0.000363461. Mean normal error fell from 0.016012248° to 0.013813445°. With the same history, the fitted table yielded 0.000195065 and 0.008540391°. The table benefits from knowing the analytic material structure. Both materials receive true coverage from the corresponding reference. In wind, switching numerical references changed 18 cover bytes and 9 frost bytes among 3,072 endpoints. In calm air the counts were 14 and 3. Neither change switched any endpoint between active and inactive support. The simulator supplied the observation bytes and true coverage directly. We did not test whether either can be estimated from photographs.

## The cost comparison

Each difference is the windy three-reading error with 128 candidate exposures minus the error with 4,096. The primary comparison used the continuous reference. The six paired percentile intervals share 5,000 draws of 96 storms. The decision uses the upper endpoint of each interval, with no claim of simultaneous confidence coverage.

| Metric | Mean difference | 95% interval | Margin | Passed |
|---|---:|---:|---:|---|
| Thickness, mm | 0.000247606 | [0.000160593, 0.000341151] | 0.001 | Yes |
| Signed order effect, mm | 0.000049040 | [0.000030387, 0.000071183] | 0.001 | Yes |
| Neural roughness | 0.000010767 | [−0.000006065, 0.000030702] | 0.00005 | Yes |
| Neural normal, degrees | 0.000030356 | [−0.000090909, 0.000168421] | 0.005 | Yes |
| Table roughness | 0.000011365 | [−0.000006112, 0.000031794] | 0.00005 | Yes |
| Table normal, degrees | 0.000073338 | [−0.000051212, 0.000223933] | 0.005 | Yes |

The cheaper fit had measurably higher thickness and order error. Both penalties stayed within the stated allowances. The [training comparison](../inverse-cost/README.md) left both roughness margins unresolved. The decision differs across samples and cannot establish equivalence in a new weather family. The 128-candidate fit is a useful inexpensive baseline alongside the dense control. It needs 393 constant-event steps for an isolated site versus 12,297, or 33 versus 777 when a bank is shared over 16 sites. Neither count predicts wall time. No new inverse network was trained. The earlier observations were noiseless apart from quantization. This study does not test images, player actions, changes in wind direction or transfer to another climate.

## Design and reproduction

We fixed the method and thresholds internally before generating this development sample. This release documents the completed experiment. The [training results](../inverse-cost/README.md) were known when we chose the engineering tolerances. The development storms use the same weather distribution, with different initial states and 16 new exposure values. [Input data and field order](../DATA.md) describe the complete fixture.

Each estimator receives the initial state, position, known pre-skip forcing and either one or three hourly triplets. It minimizes squared byte differences over midpoint candidates, choosing the lower median among ties. The future weather and true exposure are withheld during fitting. The calm control zeros wind only during the observation period. Both forecast orders share the same final block. We average sites and orders within each storm. For the order metric we first subtract dry-first thickness from wet-first thickness, then measure the absolute error of that signed difference.

We used 5,000 paired storm resamples for each screen. All readings, sites, orders, materials and UV locations stay with their storm.

- **History** uses seed 41904. Under wind the dense fit must reduce continuous thickness MAE by at least 0.005 mm and 10% relative to the last reading. The upper 95% interval endpoint for history minus last must be negative. Neural roughness error must decrease, and thickness error must beat the fixed control. Both thickness advantages must persist when [two-second integration](../integration/README.md) replaces only the reference path. The reference coverage gate is recomputed for each path.
- **Search cost** uses seed 8361. All six upper endpoints must fall strictly below the margins in the table. Only the windy comparison against the continuous reference determines this decision. All normal and roughness comparisons use the same 4 × 4 UV centres and surface seed 100.

From the repository root run `python -B development/study.py`. The [preflight](preflight.py) blocks the development loader and reproduces 144 training means and 18 interval statistics. It checks both earlier roughness failures. Only then does the [runner](study.py) read [the 96 storms](storms.jsonl). It checks the input digest from the original study, verifies disjoint sites, and requires agreement between two serial reports including full-precision score digests. The released report omits platform-specific score hashes.

The [scalar audit](../integration/audit.py) checks 32 reference paths and 192 storm-level pairs of physical errors per pass. The [surface audit](checks.py) recomputes registered roughness and normal errors on four storms under both wind conditions and both references. It obtains angles from vector cross and dot products. Both interval calculations are also checked using storm counts. These checks test numerical consistency within one model. They cannot establish its physical accuracy in nature.
