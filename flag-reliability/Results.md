# The same order error rate can reverse a forecast comparison

Suppose a saved flag says whether rain came before cold. We used each synthetic night twice, once in each order, and asked how order changed the effect of defrost. At **288/1024 (28.125%) probability of a wrong flag per history**, four frost bits plus that flag still predicted the interaction better than five adaptive frost bits when the two errors were independent. When both flags were wrong together, five frost bits did better.

This is a sensitivity calculation on 512 previously examined synthetic nights. The [design](https://github.com/yuanrui3/rain-and-salt-research/blob/5412fa3479a8e39d5b5b799ab03fe8f3714a68ec/flag-reliability/Plan.md) was published after the [correct and fully swapped cases](../chronology/README.md) were known and before scoring the mixed inputs. We changed the flag supplied to a fitted predictor at evaluation. No weather, observed frost or training record changed.

![Sign loss crosses the adaptive baseline well before interaction magnitude error. Pairing cannot change average endpoint or action error.](thresholds.svg)

## Where the advantage ended

For the primary two-second replay, the independent case still beat adaptive frost while the worst permitted pairing did not at **22 grid points**, indices 288 through 309. Exclusive and shared errors produced opposite strict rankings at 32 points, indices 288 through 319. On ten-second replay the corresponding counts were 23 and 34, starting at 299. Against uniform frost they were 22 and 34 at two seconds and 24 and 37 at ten seconds. Both replays use the same nights.

Each of the last five columns gives the first index j where the order-aware forecast no longer improved on the comparator by more than 10⁻¹⁰. **Divide by 1024** for the probability. Clean and baseline are losses at zero flag error for the order-aware model and the five-bit frost comparator. The last two columns use the smallest and largest attainable loss at each probability when pairing can differ by night.

| Step (s) | Baseline | Loss | Clean | Baseline loss | Exclusive | Independent | Shared | Smallest | Largest |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 2 | adaptive | endpoint | 0.068325 | 0.158510 | 322 | 322 | 322 | 322 | 322 |
| 2 | adaptive | action | 0.115585 | 0.290693 | 312 | 312 | 312 | 312 | 312 |
| 2 | adaptive | interaction | 0.190642 | 0.524171 | 320 | 310 | 288 | 320 | 288 |
| 2 | uniform | interaction | 0.190642 | 0.548372 | 343 | 331 | 309 | 343 | 309 |
| 2 | adaptive | roughness | 0.085983 | 0.241203 | 326 | 315 | 293 | 326 | 293 |
| 2 | adaptive | normal | 0.010287 | 0.027604 | 318 | 307 | 285 | 318 | 285 |
| 2 | adaptive | sign | 0.203423 | 0.239151 | 66 | 68 | 128 | 295 | 51 |
| 10 | adaptive | interaction | 0.198735 | 0.537903 | 333 | 322 | 299 | 333 | 299 |
| 10 | uniform | interaction | 0.198735 | 0.561298 | 356 | 343 | 319 | 356 | 319 |

Exclusive means at most one flag is wrong. Shared means both or neither. The limits let each night use the more favourable or less favourable pairing for that loss. They require the outcomes and can differ by metric. Every case has the same probability of error for each history, conditional on the night.

## Getting the direction right

The interaction subtracts the cold-first response from the rain-first response. Each response is frost after 180 seconds idling with automatic defrost minus frost after 180 seconds parked. The interaction loss averages absolute errors. Sign loss gives equal total weight to the positive and negative groups and counts zero predictions as misses. The four unresolved nights enter all other losses.

With **10% flag errors** on two-second replay, independent errors gave interaction loss 0.29872 against 0.52417 for adaptive frost. Yet sign loss was **0.25682 against 0.23915**, so the magnitude of the error and the direction score favoured different records. Shared errors raised interaction loss to 0.30926 but reduced sign loss to 0.23215. A direction score can react differently to the two flags failing together.

The [full report](results.txt) lists 120 curves and all 24 comparisons. No tested grid points tied within tolerance. Six curves stayed better through 50% error. These were the independent, shared and minimum sign losses against uniform frost at both steps. Each other curve lost its advantage once. Pairing left endpoint and action errors unchanged at each fixed rate because each averages two separate branch losses. The interaction compares branches before taking the loss.

## Verification

The [input checks](paired.py) recovered the earlier scores and sign counts before mixing flags. Each fold retained 384 training nights and excluded both orders and both actions of 128 nights. Directly changing query flags matched recombining branch outputs. An alternate renderer checked material interactions. An independent fit changed no sign or grid decision. The nearest tested loss to either decision boundary was over 0.0000039 away.

We integrated four possibilities per night with explicit probabilities and separately evaluated [quadratic curves](curves.py). Both gave the same decisions. The report lists coefficients in ascending powers, the comparator, the separate 10% calculation, the first loss index, changes in advantage, ties and boundary distance. The final section lists the first index and count for each question. These error rates are assumptions. The study does not measure how often a real saved record is wrong or how well the method transfers to new storms.

Run the original forecast and chronology checks, then from the repository root run

```sh
python -B flag-reliability/test_curves.py
python -B flag-reliability/test_report.py
python -B flag-reliability/reliability.py
python -B flag-reliability/check_curves.py
python -B flag-reliability/figure.py
```

The full CPU reproduction compares the report and figure and checks the table against a decimal reconstruction.
