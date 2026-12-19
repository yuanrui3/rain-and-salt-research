# Remembering which weather came first helped more than refining the frost reading

**At five bits per windshield, reserving one bit for weather order reduced mean action-response error by 61.8% compared with uniform frost bins.** Learning where to place the bin boundaries reduced it by 3.9%. The latter removed 88.1% of the identical-code pairs. Telling two histories apart and predicting their consequences are different tasks.

![At five bits, uniform and adaptive codes merged 252 and 30 pairs respectively. Their action errors were 0.3025 and 0.2907. Retaining one order bit gave zero merged pairs and error 0.1156.](forecast.svg)

[Design fixed before scoring](Plan.md) · [Fold model](model.py) · [Study](study.py) · [Independent numerical audit](audit.py) · [All scores by order](results.txt)

## What was predicted

We used the same 512 synthetic training nights as the [arrival-code study](../memory/README.md). Each night gives two histories containing the same rain and cold in opposite orders. The histories share the same ending. We forecast frost 180 seconds after arrival, once while parked and once idling with automatic defrost. The action response is idling minus parked. The interaction is the change in that response when weather order is reversed.

Every fit knew the starting glass temperature, the weather blocks in a fixed order independent of chronology, and the common ending. This side information was free to all methods. The five-bit budget covers only the saved arrival code. No later observation entered prediction. One model predicts both future values. A fixed quadratic ridge regression was refitted for each method in each fold. It never received the night identifier. Its two outputs were clipped to the unit interval.

Four folds kept each night’s two orders and both actions together. Only the other 384 nights contributed labels, scaling and adaptive thresholds for each forecast. We rebuilt the thresholds from scratch. The earlier all-pair construction supplied none of the cuts. The 512 nights have been studied previously. This comparison tests fitting on other pairs within that sample. It supplies no independent test on a new storm family.

## Two-second simulation

Each reported scalar error is a mean absolute error. The endpoint pools both actions and orders. Material errors compare signed action responses at the same 64 points using roughness and the distance between changes of normal vectors. Every prediction feeds the same frozen neural material. The reference uses an analytic material and the simulated future state.

| Saved input | Pairs merged | Endpoint | Action | Interaction | Roughness | Normal |
|---|---:|---:|---:|---:|---:|---:|
| Keep arrival unchanged | 0 | 0.185130 | 0.370049 | 0.655026 | 0.169043 | 0.019487 |
| 5 uniform bits | 252 | 0.164669 | 0.302487 | 0.548372 | 0.140258 | 0.015969 |
| 5 adaptive bits | 30 | 0.158510 | 0.290693 | 0.524171 | 0.134721 | 0.015338 |
| 4 uniform bits and order | 0 | 0.068325 | 0.115585 | 0.190642 | 0.052866 | 0.006195 |
| Exact reading | 0 | 0.159193 | 0.292198 | 0.527310 | 0.135418 | 0.015430 |
| Exact reading and order | 0 | 0.068418 | 0.115964 | 0.191329 | 0.053070 | 0.006218 |
| True future states, diagnostic only | — | 0 | 0 | 0 | 0.000525 | 0.000634 |

The five-bit adaptive code reduced the collision-based lower bound on action error from 0.149845 to 0.013880. Its actual forecast error fell by only 0.011794. The exact reading eliminated collisions completely but it still gave substantial prediction error. An order bit exposes the particular distinction used by this generator. A single bit cannot generally encode a long sequence of actions and weather.

## Robustness and cost

Both five-bit alternatives passed all six conditions against uniform coding at both step sizes. At ten seconds the action errors were 0.307975 for uniform, 0.296623 for adaptive and 0.119837 for the order-aware code. With eight bits in the two-second simulation the corresponding errors were 0.293466, 0.292115 and 0.115792. We did not test statistical equivalence between the order-aware code and the exact reading with order. The comparison does not show a benefit from discarding precision.

The four fitting samples required 22, 24, 24 and 25 cuts to distinguish the pairs they contained. Filling the remaining slots by bisecting wide bins led to a shared 248-byte table at five bits or 2,040 bytes at eight bits per fitted encoder. Uniform coding and the order flag require no table. All fitted methods use the same number of predictors and coefficients. We did not measure memory allocation, frame time, visual quality or actual game storage.

## Does the model just predict the common sign?

In a [post hoc check](Signs.md) we scored the sign of the interaction, giving positive and negative groups equal weight. A zero prediction counted as a miss. A constant positive answer would score 50%.

| Input | Correct positive out of 486 | Correct negative out of 22 | Balanced score |
|---|---:|---:|---:|
| 5 uniform bits | 187 | 16 | 55.6% |
| 5 adaptive bits | 364 | 17 | 76.1% |
| 4 uniform bits and order | 465 | 14 | 79.7% |
| Exact reading and order | 466 | 15 | 82.0% |

The order bit helped most on the common sign. It missed eight of the 22 negative cases. Its absolute interaction error on the four unresolved nights was 0.3722, compared with 0.0934 for uniform and 0.1250 for adaptive. These four stayed in the primary errors. The ten-second repetition gave the order-aware code a balanced score of 79.8%. Run `python -B forecast/signs.py` for the [complete class breakdown](signs.txt), including roughness and normals.

## Verification

From the repository root run `python -B forecast/study.py`, `python -B forecast/audit.py` and `python -B forecast/figure.py`. The first rebuilds the predictions and checks an augmented least-squares solution. The second reads the training prefix independently, rebuilds each quadratic design, solves with a centered singular value decomposition and checks all 20 aggregate rows. It shares the scalar encoder’s alternate cut construction and the material evaluator. The third regenerates the figure from the archived report. The top-level runner compares the live report and figure with the released files.
