# Three reliable site bits suffice for this neighborhood

When the reader knows the center of a five-site cross, a label computed from the true integer coordinates restores exact recovery from eight-bit roughness with up to one code of reading error. The neural and analytic materials both need **five distinct label values** under this fixed site-label rule. Three bits suffice. Two do not. The linear control needs no label.

## A fixed rule and a matching lower bound

Assign the site (x, y) the residue of x + 2y modulo five. Relative to the center, the possible labels differ by 0, ±1 and ±2. These residues are distinct, including on a clipped boundary. Once the reader identifies the site, the [known-site test](ProbeNoise.md) separates all 17 levels. We checked the complete decoder on every permitted reading.

Two sites conflict when they share a candidate neighborhood and different levels can yield a common reading. A conflicting pair must have different labels, even when each label is used purely for level recovery. For both spatial materials, sites 1, 13, 14, 15 and 27 conflict pairwise under one-step error. These are the center and neighbors of site 14 in the original grid order. The ten pairwise conflicts may involve different measurements. Each one rules out sharing a label for that pair.

| Material | Error limit | Conflicting pairs | Largest clique | Greedy labels | Minimum labels |
|---|---:|---:|---:|---:|---:|
| Neural | 0 | 760 | 5 | 6 | 5 |
| Neural | 1 | 969 | 5 | 6 | 5 |
| Analytic | 0 | 738 | 5 | 5 | 5 |
| Analytic | 1 | 977 | 5 | 7 | 5 |
| Linear | 0 or 1 | 0 | 1 | 1 | 1 |

The noiseless clique is 187, 199, 200, 201 and 213 for both spatial materials. A descending-degree greedy coloring sometimes used extra labels. The coordinate formula needs no site table. A separate lookup with three bits per site would add 663 bits, or 83 whole bytes, before storing observations.

The 11-bit total assumes an accurate center, a reliable label generated at the true site and a calibrated material table. It does not include the cost of obtaining registration or storing that table. This bound covers fixed labels independent of level and center. Other joint formats may use different amounts. [Two calibration readings](ProbeAnchor.md) sufficed on one phase. [Changing phase](AnchorPhase.md) broke that result, and [a forward check](AnchorForward.md) found failures even with all calibration levels. See the [plan](ProbeLabelPlan.md), [graph and decoder checks](probe_label.py) and [clique witnesses](probe-label.txt).
