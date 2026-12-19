# A missing site label can matter more for ranking materials than for choosing a forecast

Adding four bits of arrival frost reduced the error in the shaded weather-by-action interaction in all twelve comparisons, even under the least favourable permitted exchange of reference traces. In contrast, all eight material rankings with forecast states could reverse. In three of them, one exchanged pair was enough to erase a strict preference.

[Design fixed before exchanges](Identification.md) · [Calculation](identity.py) · [All 24 ranges](identity.txt) · [Original scores](Lighting.md)

## What moved?

The four surface patterns contained 22, 20, 19 and 19 mutually closest probe pairs. An exchange switches the complete reference traces for two sites in a pattern. It affects 128 nights, both weather orders, both actions and every lamp. It leaves their mean signed reference interaction unchanged. A forecast still receives its original input.

For each comparison we measured how much each disjoint exchange changes the difference between the two methods' mean absolute interaction errors. Summing only the changes that favour one method gives an attainable extreme. The opposite choice gives the other extreme. We checked both by reassigning the actual traces and recomputing the losses.

## How many exchanges erase a strict material preference?

Each cell gives the minimum count for the two-second and ten-second replays respectively. The identity mapping favours the table except for forecast states outside the plane, where the network has the lower mean error.

| State input | In plane | Outside plane |
|---|---:|---:|
| Replay | 38 / 38 | impossible / impossible |
| Weather and order | 1 / 1 | 5 / 6 |
| Also four frost bits | 2 / 3 | 2 / 1 |

For example, outside the plane at ten seconds with the extra frost information, the original neural minus table error was −0.00000226. The range with shared assignments was −0.00006546 to +0.00005192. The full range covers multiple exchanges. The minimum count only asks when the original preference can disappear.

With replay states outside the plane the table retained its advantage at both steps. This held even when different nights could choose different exchanges. By contrast, the in-plane replay advantage survived every [individual phase or lamp omission](Lighting.md) but could reverse with 38 pair exchanges. The two tests change different parts of the evaluation.

## How much of the forecast advantage remained?

We subtracted the weather-and-order error from the error with the extra arrival reading. The largest upper endpoint across all twelve comparisons was −0.0226305 for a fixed assignment and −0.0218745 when exchanges could vary by night. Negative values favour the extra information. These are differences in error on the synthetic intensity scale, not percentage reductions.

Run `python sensitivity/identity.py` with the repository dependencies. The calculation reproduces the original scores, verifies the pairing geometry, checks all extreme assignments and compares the counts with a separate recurrence. Different rows can attain their extrema with different assignments. The 512 nights are the same synthetic training cases used previously. Their correct IDs are available. These sensitivity ranges neither diagnose an actual registration failure nor establish a real-world advantage.
