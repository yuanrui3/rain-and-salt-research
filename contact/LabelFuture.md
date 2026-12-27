# How much future weather erases a storage saving?

At 64 marked choices, a single optional unit change in either direction raised the required joint-label record to the full **1,053 bits** at all 884 synthetic site, phase and model combinations. At 261 of them some depths were still indistinguishable. The second unit step separated every depth. A normal-only record stayed smaller for longer. Among nonconstant normal tables, the four group medians for reaching full width were 23 or 24 steps. Two constant tables never gained information.

The unit is one code level out of 255. These are capabilities the archive must support for every history. No particular weather path has to reveal every depth, and these horizons have no calibrated duration. A [separate patch experiment](../penalties/PatchRead.md) asks how many spatial samples preserve these distinctions when one code drives the whole surface patch.

## Exact query

After the last of k arbitrary signed doses and the remaining ordinary history, request the same fixed label after any sequence of at most h saturated unit steps. For each depth x let P₀(x) be its label. At the next horizon assign equal IDs precisely to equal triples

    (Pₕ(x), Pₕ(max(0,x−1)), Pₕ(min(N,x+1))).

The three entries cover stopping or continuing with either first step. By induction these IDs classify all future answers exactly. Use them as labels in the [existing count](MarkedMaterial.md). Each refinement can only increase or preserve the count. Its first full rounded bit width may come before injectivity. A [decoder](LabelIndex.md) can return any representative depth and apply the requested continuation before reading the original label.

For any nonconstant table at cap N ≥ 1, even monotone queries identify depth by N−1. Suppose x < y remain tied. Set d = y−x. Shifts from 1−y through N−y are all allowed. For each j from 1 to N they force the label at j to equal that at max(0,j−d). Induction would make the table constant. The bound is sharp for labels that differ only at N, since depths 0 and 1 agree until step N−1.

## Does reversing direction help?

It can. For the table `abaaaba` indexed from zero, depths 0 and 4 agree for clipped offsets −2 through 2. A decrease then an increase reaches 1 and 4, with different labels. Yet across the evaluated synthetic tables the two partitions agreed at every tested horizon.

We independently certified that negative result. For each pair compute the shortest monotone distance to a mismatch by scanning along its fixed gap in both directions. At a saturated endpoint the next step enters a smaller gap. The resulting distance was zero exactly on unequal labels and dropped by at most one under either step. Thus no word could distinguish the pair sooner. We excluded constant tables from this distance calculation. Direct padded windows, suffix counts and a separate shape recurrence checked both sides of each reported width threshold where applicable.

## Reproduction

[Plan](LabelFuturePlan.md) · [Computation](label_future.py) · [Small exhaustive test](test_label_future.py) · [Independent certificate](test_future_certificate.py) · [Results](label-future.txt)

Rows give model, phase, channel, constant count, then three triples (minimum, median, maximum) for identification, full width at k = 0 and full width at k = 64. The next two columns count earlier full width at each k. The last four give the count and first-horizon range with median for any disagreement with monotone queries. Dashes indicate an empty group. Each row covers the same 221 registered coordinates. Combinations are repeated evaluations, without an independence assumption.
