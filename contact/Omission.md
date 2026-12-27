# When five anonymous readings distinguish more shifts than six

On surface 100, the two downward steps in the [snapshot example](Identity.md) distinguish 23 shifts out of 33. If site 13 is known to be missing at every visit, the other five sites distinguish 25. In particular, the first snapshot for shifts −16 and +4 originally had three ones in each case. Removing site 13 leaves three ones for −16 and two for +4.

The observation rule changed. With six anonymous readings we cannot tell which value to remove to simulate the five-site sensor. Knowing which site was excluded **before** the readings lost their labels supplies information. With labels, dropping one coordinate can only preserve or merge classes. [Naming just one site](Tagged.md) explains what the two anonymous panels can tell us together.

## Gains and losses can coexist

For each phase we checked three intervals of span two and six possible fixed omissions. A split separates at least one formerly indistinguishable pair. A merger makes some formerly distinct pair indistinguishable. Every condition with a split also had a merger. The final three columns compare the total class counts with five versus six sites.

| Readout | Phase | Any split | Both | Higher | Lower | Same |
|---|---:|---:|---:|---:|---:|---:|
| Labels | 100 | 0 | 0 | 0 | 0 | 18 |
| Labels | 101 | 0 | 0 | 0 | 13 | 5 |
| Labels | 102 | 0 | 0 | 0 | 12 | 6 |
| Labels | 103 | 0 | 0 | 0 | 12 | 6 |
| Tracks | 100 | 12 | 12 | 0 | 18 | 0 |
| Tracks | 101 | 18 | 18 | 3 | 13 | 2 |
| Tracks | 102 | 15 | 15 | 0 | 17 | 1 |
| Tracks | 103 | 13 | 13 | 0 | 18 | 0 |
| Snapshots | 100 | 12 | 12 | 3 | 12 | 3 |
| Snapshots | 101 | 18 | 18 | 4 | 13 | 1 |
| Snapshots | 102 | 18 | 18 | 2 | 11 | 5 |
| Snapshots | 103 | 15 | 15 | 0 | 16 | 2 |

For anonymous tracks the first increase occurs on surface 101, again with two downward steps. Omitting site 4 raises the count from 21 to 24 and separates shifts −14 and +13. None of these counts gives the probability of an improvement on a new surface.

The [plan](OmissionPlan.md) followed the identity study. The [calculation](omission.py) compares sets of indistinguishable pairs. The [check](test_omission.py) counts joint classes. A split occurs exactly when the joint observation defines more classes than the original one. A merger occurs exactly when it defines more than the reduced one. The joint observation serves only to check the comparison.

Run `python3 contact/test_omission.py` from the repository root.
