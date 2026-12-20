# Four of the five soil pairs had no substitute at the same moisture reading

**Once we fixed the number of pairs at each moisture reading, every possible pairing fit the three measured bands equally well under the worst-case criterion.** The observed fit looked unusual only in a broader comparison that also varied which moisture readings contributed pairs.

[Design published before counting](https://github.com/yuanrui3/rain-and-salt-research/blob/9c92e2e467b907e54333394e9333f9224acedb89/repeat-support/Plan.md) · [Original measurement](../soil-colour/Results.md) · [Exact counts](results.txt)

## Why the comparison changes

For a single soil sample, matching on reported moisture alone left 300 observations in repeated groups. Matching on both moisture and temperature left just ten, arranged in five pairs. Each of the remaining 669 observations could choose its own spectral shape and fit exactly. Within a pair, the two records had to share one shape across 470, 550 and 650 nm, with independent brightness.

We scored each partition by the smallest relative error tolerance that could cover **every band of every pair**. Lower is better. With the observed temperature matches this tolerance lay above 0.3843% and at or below 0.3844%. We compared exact ratios before rounding.

| What stays fixed | Lower error | Equal error | Higher error | Total |
|---|---:|---:|---:|---:|
| Five disjoint pairs, equal moisture within each pair | 26,540,011 | 1,740,656 | 5,008,927,435 | 5,037,208,102 |
| Also the pair count at each moisture reading | 0 | 3 | 0 | 3 |

Of the partitions in the broader set, 28,280,667 of 5,037,208,102 (0.5614%) matched or improved on the observed fit. At the original 5% tolerance, 4,717,259,352 of 5,037,208,102 (93.6483%) passed. All three partitions in the narrower set tied the observed fit and passed 5%.

## Which pair set the error?

The five observed pairs came from five distinct moisture readings. At four readings there were just two records available. At the fifth there were three records and thus three possible pairs. The [group counts](groups.txt) distinguish their roles.

| Moisture groups contributing a pair | Records in each group | Choices for that pair | Relation to the observed worst error |
|---|---:|---:|---|
| Three groups | 2 | 1 | Strictly lower |
| One group | 2 | 1 | Equal |
| One group | 3 | 3 | Strictly lower for every choice |

The one pair that set the maximum was compulsory in the narrower comparison. Substituting either alternative for the fifth pair could never change that maximum. The narrower comparison therefore cannot distinguish temperature-based pairing from any other permitted pairing on this score. Individual errors can still differ.

The broad count includes partitions that draw from other moisture groups. It describes how often a particular fit occurs under that counting rule. It is not a significance test. Group selection, time proximity and illumination remain possible explanations. These retrospective counts cannot establish a temperature effect on colour, forecast accuracy, surface roughness or memory of past weather.

## Reproduction and limits

From the repository root, run

```sh
python -B repeat-support/test_matching.py
python -B repeat-support/test_ledger.py
python -B repeat-support/ledger.py
python -B repeat-support/test_report.py
```

Each row in [groups.txt](groups.txt) gives a count of moisture groups, records per group and number of observed pairs per group. The remaining columns count choices of one or two disjoint pairs with error strictly below the observed maximum, at or below that maximum, and at or below 5%, in that order. The [offline calculation](ledger.py) checks that nested sets of eligible pairs can produce these counts and reconstructs both comparisons with integer arithmetic. It cannot verify the sensor columns without the original source.

Derived from Felix M. Riese and Sina Keller, [Hyperspectral benchmark dataset on soil moisture](https://doi.org/10.5281/zenodo.1227836), 2018. We grouped the same three camera bands by probe readings and counted alternative matches. See the [source revision](https://github.com/felixriese/hyperspectral-soilmoisture-dataset/blob/c6710683a9b0802bd2e89b6beb910a71205be428/README.md) and [CC BY 4.0 notice](https://github.com/felixriese/hyperspectral-soilmoisture-dataset/blob/c6710683a9b0802bd2e89b6beb910a71205be428/LICENSE).

To [check the original measurements](source.py), set `SOURCE` to the file described in the [original reproduction instructions](../soil-colour/Results.md#data-and-reproduction). With shell pipeline failure detection enabled run

```sh
python -B repeat-support/source.py < "$SOURCE" | cmp - repeat-support/groups.txt
```

This repeats both source checks, compares all 233 possible pair scores with the original cycle calculation, checks the five observed scores and verifies the group sizes and pair counts independently. A direct count using vertex degrees must agree with enumeration of disjoint pairs within each group and the offline reconstruction.
