# Pooling sites can reverse both material rankings

In this constructed comparison, Y has lower error when each source receives the same weight. X has lower error when every registered site receives the same weight. **Both rankings use identical predictions and identical observations.** The difference is how much influence one densely sampled pair receives.

## The example

Source S has two paired histories with one and five registered sites. Source T has one pair with two sites. Under the signal light every site has reference intensities (1, 0) for histories A and B. X predicts the five-site pair correctly and exchanges A and B everywhere else. Y does the reverse. Under a second, unchanged light all reference and predicted intensities are 1/2.

The [proposed comparison](Plan.md) averages sites within each pair, pairs within source, then sources equally. Under this rule the five-site pair gets one quarter of the weight. Counting every site equally gives that pair five eighths.

| Signal light | X contrast error | Y contrast error | X branch error | Y branch error |
|---|---:|---:|---:|---:|
| Equal sources after averaging within each | 3/2 | 1/2 | 3/4 | 1/4 |
| Pooled sites | 3/4 | 5/4 | 3/8 | 5/8 |

The unchanged light contributes zero throughout. Giving the two lights equal weight halves every error and leaves both rankings intact. Repeating the five-site observations once with new site identifiers leaves all nested means unchanged. It moves the pooled signal contrast errors to 6/13 for X and 20/13 for Y.

## How large can the change be?

Let w and v be probability weights over the same sites. Their total variation distance D is half the sum of absolute weight differences. The positive changes sum to D, as do the magnitudes of the negative changes.

For intensities in [0,1], absolute error in the signed A minus B contrast lies in [0,2]. The difference between two methods therefore lies in [−2,2] per site. Moving weight D from one extreme to the other changes the average method difference by at most **4D**. For mean absolute branch error the corresponding bound is **2D**.

Both bounds are sharp together. Use (1,0) everywhere and give one method the correct prediction and the other the exchanged one. Choose which is correct by the sign of the weight change. In the eight-site example D = 3/8. The contrast difference changes by 3/2 and the branch difference by 3/4 under the signal light.

## What the check establishes

The [calculation](light_weights.py) verifies all 64 binary reference and two-method branch combinations for one site, then checks all 256 assignments of correct and exchanged predictions to eight sites. It compares explicit weights with nested averages and rejects incomplete or duplicated observations. The [table](light-weights.txt) includes both lights and their average.

The choice of weights defines the question. Equal site weights describe a uniformly sampled entry in this record. Equal source weights describe a uniformly sampled source followed by a pair and then a site. Neither can establish that the sources are independent. The [grouping check](../split/Results.md) addresses shared identities separately. The [plan](LightWeightsPlan.md) uses invented labels only. No material model was evaluated.
