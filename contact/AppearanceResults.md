# When knowing the film beats guessing the average surface

**Both the network and the fitted table beat the best shared answer on all eight distinct pairs, for both roughness and normals.** Each model received the exact film depths. A simpler material also benefited from those depths, yet its roughness error exceeded the best shared answer in seven pairs. Access to the state and accuracy of the material matter separately.

[Protocol published before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/7a8fbdc66e28e85d51377ca4955c63a177ab1e95/contact/Appearance.md) · [All outputs](appearance.txt) · [Analytic lower bound](RoughnessBound.md)

## What was hidden?

Two drying histories can leave the same wet areas and even the same amount of film on each branch. We took the [ten examples](zones.txt) selected for differences in physical stamp response. Each includes a stamped and an unstamped surface for both histories. The grid and continuous examples for the stamped total repeat under both totals. We retained all ten rows and counted each distinct history pair once.

At every site we subtracted the unstamped material from the stamped material. We measured joint RMS error across the two histories and all 221 sites, with each normal difference counted as one vector. A predictor restricted to the shared observations must give the same answer twice. We gave that predictor the best possible answer for each pair, the midpoint of the two target fields. Its error H is half the RMS distance between those fields. Both channels had positive separation above the specified tolerance in all eight pairs.

## Two comparisons

The first column of counts compares each method with the best shared answer. The second compares it with its own average prediction applied to both histories. Each entry gives **wins / ties / losses**. The latter test isolates whether the predicted variation helps while keeping the model's mean fixed. Both averages are diagnostic controls that require privileged information.

| Field | Method | Against best shared answer | Against own average |
|---|---|---:|---:|
| Roughness | Network | 8 / 0 / 0 | 8 / 0 / 0 |
| Roughness | Table | 8 / 0 / 0 | 8 / 0 / 0 |
| Roughness | Base | 1 / 0 / 7 | 8 / 0 / 0 |
| Roughness | Omit action | 0 / 0 / 8 | 0 / 8 / 0 |
| Normal | Network | 8 / 0 / 0 | 8 / 0 / 0 |
| Normal | Table | 8 / 0 / 0 | 8 / 0 / 0 |
| Normal | Base | 0 / 0 / 8 | 0 / 8 / 0 |
| Normal | Omit action | 0 / 0 / 8 | 0 / 8 / 0 |

The base material uses a linear roughness response and a flat normal. Its only primary win came on roughness for the integer-grid example with masks alone. Its normal never responded to film. Omitting the action predicts zero effect everywhere.

## A case with both totals known

For losses (32, 80) and (1824/41, 64) in units of 1/256 mm, both total readings agree across histories. Here are the joint errors to eight decimal places.

| Field | Best shared | Network | Table | Base | Omit action |
|---|---:|---:|---:|---:|---:|
| Roughness | 0.00690798 | 0.00020482 | 0.00001612 | 0.01398567 | 0.07130787 |
| Normal | 0.00111176 | 0.00032665 | 0.00027317 | 0.01160285 | 0.01160285 |

For roughness the base model improved on its own average error of 0.01553282. Its midpoint bias alone was 0.01391217, already greater than the best shared error. Even reproducing the variation perfectly with that bias would fail the primary test.

The [analytic inequality](RoughnessBound.md) gives a larger worst-case roughness floor of about 0.00875866 over the full continuous domain with both totals. The example above realizes only half the maximum physical separation.

## Checks and scope

The fully dry control gave zero throughout. Near clearance H fell to 1.10078e-07 for roughness and 1.85634e-08 for normals. Both controls lie outside the main loss range and are excluded from the counts. These examples were chosen for physical separation on a single synthetic surface. We cannot infer how often the effect occurs, whether players can see it, whether the depths can be recovered in practice or whether the network is preferable to the table.

Run `python -B contact/appearance.py` at the repository root. The [scorer](appearance.py) verifies the rational observations and the scalar analytic surface. Pair rows list the observation, role, channel, method, H, joint error, midpoint bias, difference error, error using the model's own average, and both decisions. Distinct rows report wins, ties, losses and the number of resolved pairs. Run `python -B contact/check_appearance.py` to [replay the results](check_appearance.py) using a dense table basis and explicit network layers. Run `python -B contact/test_appearance_report.py` to check both tables and `python -B contact/test_roughness_bound.py` to check the bound.
