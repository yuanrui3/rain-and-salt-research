# A matched reversal when both materials leave uncertainty

The [first matched comparison](ActionMatched.md) always gave at least one material a perfect score with all readings. We changed the observation protocol and expanded the candidate set. For each of two previously inspected phases we used 1,178 nearby site pairs and all 32 ordered assignments of adjacent levels per pair. We matched both sites, both levels, the action and the observation protocol across materials. Each binary pair has equal priors.

The primary test reads roughness at levels 5 and 13 and then at the unknown level. Each byte receives independent uniform integer error from −2 through 2. Identification error is the count of common triples divided by 250. The minimum squared error for an action effect equals half that probability times the squared distance between the two effects. We predict the change from the starting state. The normal change is a vector.

| Phase | Both perfect | Only neural perfect | Only analytic perfect | Positive tie | Neural lower, both positive | Analytic lower, both positive |
|---|---:|---:|---:|---:|---:|---:|
| 142 | 37,089 | 120 | 79 | 170 | 113 | 125 |
| 251 | 36,981 | 134 | 83 | 265 | 103 | 130 |

Only **471 of 75,392** assignments gave positive, unequal errors. The remaining comparisons cannot show a strict reversal. Among these 471 assignments, each tested with four actions, the material with lower identification error had higher squared prediction error in **219 of 1,884** roughness comparisons and **12 of 1,884** normal comparisons. There were no reversals for level, whose effects coincide across materials.

| Action | Roughness reversals, phase 142 | Roughness reversals, phase 251 | Normal reversals, phase 142 | Normal reversals, phase 251 |
|---|---:|---:|---:|---:|
| Add eight | 18 | 33 | 4 | 3 |
| Floor halve | 51 | 11 | 2 | 1 |
| Subtract four | 65 | 15 | 1 | 0 |
| Clear | 8 | 18 | 1 | 0 |

In the first reversal, at phase 142, the alternatives are site 3 at level 2 and site 15 at level 3. Adding eight levels gives neural and analytic identification errors of 6/250 and 8/250. The corresponding squared errors for the roughness change are 2.577 × 10⁻⁸ and 7.595 × 10⁻⁹. The smaller probability of confusion cannot offset the larger difference between possible effects.

Across the eligible assignments in each phase, the neural material had higher mean identification error. Its mean squared roughness error was lower for adding, halving and subtracting, and higher for clearing. Its mean squared normal error was higher for every action. The two materials produce different effects, so these losses describe predictability within each material. Accuracy against a common physical target remains untested.

With the same calibrations and one-code noise only four assignments qualified across both phases. Eligibility is sensitive to the assumed sensor. These are synthetic, overlapping comparisons with deliberately varied noise and two reused phases. They cannot estimate how often a player would see a difference.

[Plan](ActionPositivePlan.md) · [Calculation](action_positive.py) · [Counts and means](action-positive.txt)

Bank rows give phase, error radius and number of readings followed by the six counts in table order. Loss rows give reversals, ties, agreements and mean neural minus analytic loss. The means use eligible assignments only. [Full means](ActionPopulation.md) include all assignments.
