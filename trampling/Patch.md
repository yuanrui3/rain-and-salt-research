# One patch can hide exactly what two sites reveal

The [single-site example](Timing.md) separates a batch of passes from spaced visits by measuring two recovering signals. A sensor that averages over a patch can lose that distinction. **In the construction below, every linear average of the specified recovery channels over the same footprint agrees between the two action histories.** The sites, weights and local recovery clocks stay fixed. Only the dates of the passes change.

![Five passes are spaced or batched between two recovery intervals. Site A and B contribute opposite changes of equal magnitude when weighted.](patch.svg)

## Two sites and one assessment

As before, each pass affects half of the remaining unaffected fraction. Use five visits labelled 0 through 4. Place all five passes at visit 2 or one pass at every visit. Read immediately after visit 4. Normalize each loss by 31/32, the loss after five consecutive passes without recovery.

* Site A contributes 8/9 of each reading. It recovers once, between visits 1 and 2.
* Site B contributes 1/9. It recovers once, between visits 2 and 3.

Recovery multiplies the first signal by 1/2 and the second by 1/4. All other intervals preserve both signals. These are invented clocks and weights. Both sites receive the same passes.

| History | A first | A second | B first | B second | Patch first | Patch second |
|---|---:|---:|---:|---:|---:|---:|
| Batch | 1 | 1 | 1/2 | 1/4 | 17/18 | 11/12 |
| Spaced | 59/62 | 115/124 | 55/62 | 103/124 | 17/18 | 11/12 |

The first signal decreases at A and increases at B when passes are spread out. Its changes are −3/62 and +24/62. The 8 to 1 weighting cancels them. Equal area weights would reveal a difference. Whether a sensor sees these sites in the assumed proportions is a [measurement question](../observability/Angular.md).

## Why adding recovery rates can fail

Let p be the fraction left unaffected by a pass, with 0 < p < 1. A particular channel retains a fraction r during its site's one recovery interval, with the same r at the other site. Work in raw loss units.

At A only the first two spaced passes precede recovery, while all batch passes follow it. Three later passes attenuate that difference by p³. At B the batch precedes recovery but the last two spaced passes follow it. The spaced-minus-batch differences are therefore

    A    −p³ (1 − p²)(1 − r)
    B        (1 − p²)(1 − r).

Using weights 1/(1 + p³) and p³/(1 + p³) cancels the differences for every r. The two site clocks matter, but a new rate alone cannot recover the history. This holds for arbitrarily many channels with the same p, local event times and measurement weights. Any subsequent sequence of identical affine updates at the two sites preserves the equality of patch averages, since an affine map commutes with averaging. Further site-dependent recovery need not preserve it.

## Which measurement separates the histories?

Let a and b denote the normalized first and second signals at a site and let E denote averaging over sites. The apparent gap of 2/81 in the patch means is identical for both histories. By the elementary variance decomposition,

    E[b] − E[a]² = E[b − a²] + E[(a − E[a])²].

In the batch all of that gap is spatial. Under spaced visits the first term is 70/2883 and the second is 32/77841. A registered measurement of the first signal at each site lets us form E[a²] before pooling. Subtracting it from E[b] gives zero for the batch and 70/2883 for the spaced visits. Squaring the patch mean instead would lose this information. A calibrated sensor that averages the local square directly would also work in this example.

This diagnostic uses the specified two-rate law, matched weights and resolved sites. If the sites are still internally mixed, the same ambiguity can recur at a finer scale. A real material or neural renderer need not produce the required quadratic response. The construction establishes an information loss under one observation rule. It does not establish that such cancellation is frequent in real vegetation.

[What if the local response is uncertain?](Calibration.md) A reading can separate the histories at each fixed setting and still admit two explanations if the setting is unknown.

## Reproduce

Run `python -B trampling/patch.py` for the [site and patch calculation](patch.py) and [exact fractions](patch.txt). Run `python -B trampling/test_patch.py` for [direct event checks](test_patch.py). They cover four pass strengths, four recovery factors and eight powers of each factor. Across those 128 combinations, both schedules matched the analytic average before and after two further shared recovery intervals separated by another pass. The tests also verify that equal weights break the original tie. Run `python -B trampling/patch_figure.py` to regenerate the [diagram](patch_figure.py).
