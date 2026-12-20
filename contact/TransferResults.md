# A better memory rule for the exact shader lost with the network

**Averaging the two extreme histories increased the neural shader’s worst-case error at all 13 primary probe positions.** These represented only four distinct sets of possible histories. The fitted table improved at four positions and got worse at nine. With the exact material, the same averaging rule had [reduced error at all 13](ContinuationResults.md).

[Protocol published before evaluation](https://github.com/yuanrui3/rain-and-salt-research/blob/e3e51e6a572af819ffdd00191c28bd056a932e95/contact/Transfer.md) · [All 3,120 comparisons](transfer.txt) · [Summary and primary scores](transfer_summary.txt)

![Saving two histories lowered error for the analytic shader in all four groups. The network got worse in every group, and the table improved in the middle two groups.](transfer.svg)

## What changed?

We kept the stamped patch, the probe readings and the next second of drying fixed. **One** saves the feasible history nearest the middle of the possible drying range. **Two** saves both extremes and averages their predicted responses after the event. Each response is the stamped normal minus the unstamped normal at each of 221 sites. We replaced the exact material used for prediction with a fixed network or a fitted lookup table. The reference remained the analytic material.

The primary test uses both depth readings and a bounded error of 1/256 mm per reading. The table gives the change in worst-case RMS error, Two minus One, multiplied by one million. Positive numbers favour One.

| Probe centres (cm) | Possible drying allocation | Network | Table |
|---|---|---:|---:|
| −6 to −2 | [3/4, 1] | +0.1038 | +0.2702 |
| −1 to +1 | [1/7, 1] | +0.9011 | −0.7813 |
| +2 | [2/5, 1] | +0.5095 | −0.4486 |
| +3 to +6 | [7/9, 1] | +0.0829 | +0.2944 |

The largest neural increase was **9.01 × 10⁻⁷ RMS**. At the central position the error rose from about 0.00056486 to 0.00056577. These results refute uniform improvement under this loss. They give no evidence that a player could see the change.

## Why can the ordering reverse?

The optimal centre is the average of the two **true** endpoint responses. Averaging two fitted outputs can move the prediction farther from that centre. This happened with the network in every primary group. For example, at the central position the distance to the optimal centre rose from 0.00045736 to 0.00045857. Distance alone does not determine the winner. The direction of the error relative to the line joining the two extremes also matters.

An intermediate history could be worse than either endpoint for a displaced prediction. We used [bounds on the analytic derivatives](Transfer.md) to check this possibility over the entire interval. In every primary case we proved that an endpoint attains the maximum for each prediction. Across the sensitivity checks, the endpoint proof failed for 22 Two predictions and one One prediction, all with the network under Left. Even the resulting wider bounds separated the two rules. The largest interval width was 1.92 × 10⁻⁵ RMS.

## Sensitivity to the event

Each cell shows **wins / losses / ties for Two**. Each event uses the same 260 constructed observations. Counting identical sets of feasible histories once leaves 36. These counts describe a synthetic design and do not estimate player experience. All decisions used the predeclared 10⁻⁹ RMS tolerance. None remained unresolved.

| Event | Network, all | Network, distinct | Table, all | Table, distinct |
|---|---:|---:|---:|---:|
| Dry | 33 / 182 / 45 | 11 / 24 / 1 | 161 / 54 / 45 | 22 / 13 / 1 |
| Hold | 33 / 182 / 45 | 11 / 24 / 1 | 200 / 15 / 45 | 29 / 6 / 1 |
| Wash | 33 / 182 / 45 | 11 / 24 / 1 | 200 / 15 / 45 | 29 / 6 / 1 |
| Left | 121 / 94 / 45 | 18 / 17 / 1 | 208 / 7 / 45 | 32 / 3 / 1 |
| Right | 129 / 86 / 45 | 21 / 14 / 1 | 178 / 37 / 45 | 27 / 8 / 1 |
| Clear | 0 / 0 / 260 | 0 / 0 / 36 | 0 / 0 / 260 | 0 / 0 / 36 |

Dry applies the original one-second rate. Hold leaves the film unchanged. Wash halves the left side. Left and Right place a drying threshold halfway through the respective zone’s range of possible base depths. Clear removes the film everywhere. The 45 singleton cases always tied.

The neural and table models used identical training samples on seeds 0–15. Seed 100 was excluded from fitting but used in previous studies. This comparison tests two fixed prediction rules on one reused surface. It cannot show that retaining additional information is intrinsically harmful. A predictor with both extremes could also ignore one or apply a different rule.

## Verification and reproduction

The first independent check treated every finite collection of isolated histories as if it contained only endpoints. Four reports include three isolated histories. The verifier stopped at one of them. We corrected that shortcut in the verifier and added a regression check. The original predictions, error bounds and decision rule stayed unchanged.

From the repository root run the following commands. The [independent verifier](verify_transfer.py) evaluates separate shader formulas, reconstructs the films and checks all projected derivative bounds, controls and decisions. It verifies the stored and regenerated numbers to 10⁻¹⁰ absolute RMS, requiring exact agreement on the analytic bounds, endpoint certificates and decision labels.

```sh
python -B contact/test_transfer_bound.py
python -B contact/test_transfer_geometry.py
python -B contact/transfer.py
python -B contact/verify_transfer.py
python -B contact/test_transfer_report.py
python -B contact/transfer_summary.py
python -B contact/plot_transfer.py
python -B contact/test_transfer_text.py
```

Each [report row](transfer.txt) gives model, event, error setting, centre, instrument, two bounds on the analytic optimum, a block for Two, a block for One and the decision. Each block contains lower and upper error, the endpoint certificate flag and lower and upper distance to the optimal centre. All bounds are integers in units of 2⁻⁶⁴. The [summary](transfer_summary.txt) uses ordinary RMS units.
