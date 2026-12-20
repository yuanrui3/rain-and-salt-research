# Which storms change the comparison when removed?

**Of 38 removals that changed the pooled pattern with eight-bit frost, only three involved a storm that showed the pattern itself.** The other 35 would be missed by checking only those examples.

## What the published totals already tell us

A model can be sensitive to a training example even if that example does not display the effect being studied. Here the effect is lower drift in ice thickness together with higher drift in both material channels. Drift measures how the predicted influence of weather order changes with update timing.

We compare two roles of storm j. First, does it show this pattern when scored by models trained without its fold? Second, do the other 163 storms lose the pooled pattern when we omit j? The [comparison plan](OverlapPlan.md) keeps removal from scoring alone separate from removal that also changes three training folds.

Suppose a storms show the pattern and b omissions lose it. At most min(a,b) indices can be shared. At least max(0,a+b−164) must be shared because the union has at most 164 members. Using the [individual totals](../penalties/Concentration.md) and [omission counts](Results.md), these are the possible intersections before linking by storm.

| Frost | Omitted from | Examples | Failing omissions | Possible overlap |
|---|---|---:|---:|---:|
| Eight-bit | Scoring and training | 12 | 38 | 0–12 |
| Eight-bit | Scoring only | 12 | 0 | 0 |
| Continuous | Scoring and training | 26 | 2 | 0–2 |
| Continuous | Scoring only | 26 | 1 | 0–1 |

Even if every eight-bit example were influential by this criterion, at least 26 of the 38 failures would have to come from outside that group. The analogous lower bound is zero with continuous frost.

## Linking by storm index

Each row partitions the same 164 storm pairs. “Example” means the individual storm shows all three directions. “Lost” means the remaining storms no longer show all three directions in their pooled scores. Indices start at zero.

| Frost | Omitted from | Example, lost | Example, kept | Other, lost | Other, kept | Example and lost indices |
|---|---|---:|---:|---:|---:|---|
| Eight-bit | Scoring and training | 3 | 9 | 35 | 117 | 73, 114, 120 |
| Eight-bit | Scoring only | 0 | 12 | 0 | 152 | None |
| Continuous | Scoring and training | 1 | 25 | 1 | 137 | 30 |
| Continuous | Scoring only | 1 | 25 | 0 | 138 | 30 |

With the eight-bit fits fixed, removing any one score preserved the pattern. In every one of the 38 failures the result changed only when the remaining storms were scored after refitting. With continuous frost, removing pair 30 from scoring was sufficient. The additional failure after removing pair 106 from training involved a storm outside the 26 examples.

We [fixed the comparison](https://github.com/yuanrui3/rain-and-salt-research/blob/613b01429af289c8e32671d72966964c76c351e7/deletion/OverlapPlan.md) after seeing both sets of totals. We replayed the original cross-fitted predictions. For every deletion we recomputed the fixed-fit RMS over the retained storms and checked both objectives against the archive to absolute tolerance 10⁻⁹. We checked all sign triples and all omission failures before combining the labels. A change within ±10⁻⁹ counts as a tie and fails the three-direction criterion.

[Four tables in machine-readable form](overlap.txt) · [Linkage](link_overlap.py) · [Fault checks](test_link_overlap.py) · [Independent recount](audit_overlap.py)

## Interpretation

[Koh and Liang](https://proceedings.mlr.press/v70/koh17a.html) used influence functions to connect predictions to training cases. [Feldman and Zhang](https://proceedings.neurips.cc/paper/2020/hash/1e14bfe2714193e7af5abc64ecbd6b46-Abstract.html) studied both memorization and the influence of training examples on individual test predictions. Our individual indicator concerns a prediction made without that example in training. Our deletion indicator concerns a pooled comparison between two objectives. Neither measures memorization.

An omission can change out-of-fold predictions for other folds and also remove a score. Comparing the two omission rules keeps the remaining scored storms identical. A shared index alone cannot establish the source of a reversal. The deletions reuse almost the entire sample and provide no estimate of the frequency of reversals in new weather.
