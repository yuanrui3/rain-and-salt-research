# More frost bits sometimes changed a correct ranking

Increasing frost precision from eight to sixteen bits reduced the number of storm pairs with a different drift ranking from 84 to 9 out of 164. **Four pairs that agreed with the continuous calculation at fifteen bits disagreed at sixteen.** Even the total count moved in the wrong direction once, from 71 at nine bits to 74 at ten.

## What counts as agreement?

For each synthetic storm pair, compare the effect of moving the intermediate update on the wet-first minus dry-first shading contrast. Take the root mean square over 16 sites, summing squared normal components before averaging sites. Compare this drift under the higher and lower interaction weights. Call the result lower, tied within 10⁻⁹, or higher. Repeat with the same neural material, reference coverage and physical predictions after rounding the frost input. Continuous frost is the reference for this comparison. It does not establish physical accuracy.

The two channel columns give **opposite strict signs / new ties / lost ties** relative to continuous frost. Either counts each pair once if at least one channel differs. Lost and regained count transitions in joint agreement since the preceding row. The bit cost covers four cells, each with a frost code and an eight-bit coverage input. It excludes alignment, the shared model, geometry and other state.

| Frost bits | Input bits | Roughness | Normal | Either | Lost | Regained |
|---|---:|---|---|---:|---:|---:|
| 8 | 64 | 15/69/0 | 13/67/0 | 84 | — | — |
| 9 | 68 | 17/51/0 | 17/49/0 | 71 | 9 | 22 |
| 10 | 72 | 24/38/0 | 31/36/0 | 74 | 19 | 16 |
| 11 | 76 | 22/24/0 | 28/22/1 | 55 | 12 | 31 |
| 12 | 80 | 25/15/1 | 25/18/2 | 54 | 21 | 22 |
| 13 | 84 | 22/11/0 | 20/13/0 | 42 | 16 | 28 |
| 14 | 88 | 13/7/1 | 8/10/3 | 29 | 9 | 22 |
| 15 | 92 | 11/2/2 | 9/1/2 | 18 | 10 | 21 |
| 16 | 96 | 3/3/1 | 3/3/1 | 9 | 4 | 13 |

At sixteen bits each channel disagreed on seven pairs. Five of those pairs were common to both channels. The [margin check](FrostMargin.md) measures the gaps behind these counts.

## A single example

On the [previously selected example](RoundingCodes.md), both continuous rankings were lower. H and L below mean higher and lower drift under the stronger interaction weight. Equal inputs require the same frost and coverage codes across schedules for each history in that arm.

| Frost bits | Roughness | Normal | Lower arm equal | Higher arm equal |
|---|---|---|---|---|
| 8 | H | H | yes | no |
| 9 | H | H | yes | no |
| 10 | H | H | no | no |
| 11 | L | L | no | no |
| 12 | H | L | no | no |
| 13 | L | L | no | no |
| 14 | H | L | no | no |
| 15 | L | L | no | no |
| 16 | L | L | no | no |

The grids have denominators 2ᵇ − 1 and their thresholds move. Two numbers on opposite sides of 10.5/255 can round to different eight-bit codes and the same nine-bit code. The [tests](test_frost_depth.py) include such a case. This example illustrates why a finer grid gives no general guarantee for a comparison.

The [design](FrostDepthPlan.md) uses previously inspected training inputs. The [replay](frost_depth.py) checked nearest rounding with half ties upward by exact integer ratios and fractions. It found zero mismatches with the historical byte codes. A second calculation grouped the weather histories before subtracting and verified all RMS directions. Run `python -B penalties/test_frost_depth.py`. These comparisons measure sensitivity to precision on fixed sites. They give no visibility threshold or minimum game storage requirement.
