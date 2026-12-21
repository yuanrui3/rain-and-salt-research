# Paying for both sides of an action

**The spherical construction failed its primary test.** At twelve seconds, Arc and Linear tied. At eight seconds Arc preserved the two individual normal maps slightly better but preserved their difference slightly worse. Both differences were below 0.00000004 RMS. Neither comparison shows a visible advantage.

[Protocol published before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/6df9559dfa45eec379237432f860c9e53bb4a988/hodge/PairPlan.md) · [All scores](pair_scores.txt) · [All comparisons](pair_decisions.txt) · [Independent checks](pair_audit.py)

## The comparison

We compressed two maps of 221 unit normals each, with and without a stamp on a drying film, for **476 bytes total** including border values and scales. The [earlier 214-byte experiment](Results.md) supplied a free reference map. The different budgets and targets preclude a compression ratio between the studies.

Each row below gives RMS vector errors multiplied by 1,000 for the analytic material, Split transform and outgoing edges. E scores the two endpoints together, D the signed stamp effect and C the common error. We checked E² = C² + D²/4 on the unscaled scores. All three measures use the original sites.

| Seconds | Representation | E | D | C |
|---:|---|---:|---:|---:|
| 8 | Separate | 3.14204554 | 4.33565767 | 2.27441603 |
| 8 | Coupled | 3.06445599 | 2.19262325 | 2.86164137 |
| 8 | Chart | 3.13998088 | 4.33290857 | 2.27287389 |
| 8 | Linear | 3.06260354 | 2.18863848 | 2.86042058 |
| 8 | Arc | 3.06259119 | 2.18866995 | 2.86040133 |
| 12 | Separate | 1.08114099 | 1.52896425 | 0.76448213 |
| 12 | Coupled | 1.08114099 | 1.52896425 | 0.76448213 |
| 12 | Chart | 1.08095654 | 1.52870340 | 0.76435170 |
| 12 | Linear | 1.08095654 | 1.52870340 | 0.76435170 |
| 12 | Arc | 1.08095654 | 1.52870340 | 0.76435170 |

At eight seconds a simpler choice mattered more. Chart encodes each branch separately in coordinates centred on the upward normal. Linear encodes their mean and half difference in those coordinates. That change reduced D by 49.5% and increased C. Coupled made the same change with slopes instead and also improved D against Separate. Changing only the coordinates from Separate to Chart improved both E and D at both reported times. The [full comparison](pair_decisions.txt) keeps the four comparisons separate, with endpoint sign first and response sign second. W means smaller error for the first method, T a tie within 10⁻¹², L larger and X invalid.

## Why the primary case tied

At twelve seconds the omission branch was straight up everywhere. At any site let u be the marked normal's coordinates in Chart. The midpoint on the short great circle has coordinates u/2. Moving the remaining half step back to the pole gives the same u/2. Linear also stores u/2 twice. The same deterministic spatial quantizer applied to both fields returns two identical fields. The Arc decoder travels along a single meridian, reaching the pole on one branch and doubling the decoded step on the other. Thus the two methods coincide here up to numerical precision. This explanation is retrospective. We retained the original decision.

Of all 162 Arc versus Linear comparisons, 90 tied on both measures. In the other 72 Arc had lower E and higher D. This trade-off occurred at 3, 7, 8 and 10 seconds across all three materials, two edge assignments and three spatial codes. No reconstruction was invalid. These are repeated measurements of one synthetic trace. We used each material's own uncompressed output to isolate coding error. The scores give no estimate of accuracy against real film or of how often either outcome will occur elsewhere.

## A constructed exception using the same bytes

The observed trade-off is not universal. Here is a separate example chosen to demonstrate that limitation. At one site set the two normals to (sin r cos t, ±sin t, cos r cos t), with the negative sign for omission. Put the same formula at two other sites with angles (1.4, 0) and (0, 1.4) to fix the quantizer scales. Use radians and leave every other site vertical. All three sites lie inside the grid.

With Direct and a fixed edge assignment, all six encodings below produce **one identical 476-byte payload**. The decoder still needs to know which rule to apply. Values are RMS times 1,000 over the full patch.

| r | t | Arc E | Arc D | Linear E | Linear D |
|---:|---:|---:|---:|---:|---:|
| 0.67 | 0.79 | 3.364608 | 0.942120 | 5.257705 | 5.001523 |
| 0.67 | 0.74 | 5.261884 | 5.794157 | 4.052535 | 0.149486 |
| 0.64 | 0.74 | 4.473149 | 5.794157 | 5.541711 | 0.149486 |

For Arc the magnitudes in the two fields are r and t. For Linear put h = arccos(cos r cos t). The magnitudes are h sin r cos t / sin h and h sin t / sin h. In each case the same two values round to codes of magnitude three and four. Arc decodes the normal formula above at those quantized angles. Linear instead exponentiates the two combined vectors from the pole. The [construction](pair_example.py) checks both decoder formulas and both assignments. A selector that sees only the payload cannot choose the better decoder in all three cases. An encoder that sees the original normals could communicate a choice at additional cost. The study did not test adaptive selection.

## Reproduction

From the repository root run the following commands in the [documented environment](../README.md). The two score readers use the archived text files. The full runner compares regenerated outputs with those archives.

```sh
python hodge/test_pair_score.py
python hodge/pair_score.py
python hodge/pair_decisions.py
python hodge/pair_audit.py
python hodge/pair_example.py
```

[The audit](pair_audit.py) recomputes the angular coordinates, reconstructs the payloads independently, checks the error components and reads back all five primary files with a second decoder. Both branches are available when encoding. The experiment measures storage for paired evidence, without estimating installation size, runtime, single-branch prediction or player perception.
