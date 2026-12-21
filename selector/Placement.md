# Did the encoder choose the right blocks?

**The same encodings gave opposite rankings when evaluated at different sites.** The original corner favoured Change by 0.225 millionths. Averaging over all positions in the sampled blocks favoured Level by 0.181 millionths. We can separate the effect of using more basis blocks from the benefit of choosing *which* blocks get them.

This is a retrospective calculation on the [published score table](https://github.com/yuanrui3/rain-and-salt-research/blob/b32030707a98acd3e77b0c31e4be1b0c7610d93e/selector/scores.txt). We use only the two-second normal interaction loss from the [defrost replay](Results.md). Every number below is in millionths of squared normal-vector distance unless stated otherwise. Smaller loss is better.

![Map of all sixteen in-block positions and contributions to the reversal](positions.svg)

## A comparison with the same number of each block type

At one position within each of the 64 sampled blocks on a tile, let D, B and L denote the mean losses of the pure direct method, the pure basis and Level. Level uses the basis in a fraction f of these blocks. Change chose the basis in every sampled block. It therefore has loss B even though it differs from the pure basis elsewhere on the tiles.

Keep the number of each type chosen by Level but randomly permute their placement among the 64 blocks. Every block now has probability f of getting the basis. Linearity of expectation gives the exact mean loss R under that permutation, without any simulation.

    R = (1 − f) D + f B
    Change minus Level = B − L = (B − R) + (R − L)

The first term is the effect of moving from the randomized mix to all basis. The second is the saving from Level's placement compared with random placement. We form both terms within each tile before averaging tiles equally. This holds the coefficients, ranges and encoded records fixed. It works because the decoder reads the block at a texel centre without filtering across blocks, and the method choice stays fixed across all four action branches. It would require a new argument for spatial filtering across blocks or a percentile score.

| Positions | All basis minus randomized mix | Randomized mix minus Level | Change minus Level |
|---|---:|---:|---:|
| Original corner | −0.285224 | +0.060593 | −0.224631 |
| All sixteen | −0.242475 | +0.423844 | +0.181369 |

At both scales the all-basis choice beats the randomized mix. At the original corner, Level's placement recovers only part of the difference. Across the full sampled blocks, that saving exceeds the disadvantage of the mix on **each of eight tiles**.

## Recovering two conditional means

The alternative method in each block was already evaluated in the pure controls. No individual errors have to be reconstructed. For blocks where Level chose direct, the loss difference B − L comes only from those blocks. Likewise L − D comes only from blocks where Level chose basis. Within each tile both groups are nonempty.

    Mean basis minus direct on Level's direct blocks = (B − L) / (1 − f)
    Mean basis minus direct on Level's basis blocks  = (L − D) / f

Across all sixteen positions, the corresponding means were +0.353 and −1.362 after giving each tile equal weight. Level assigned the lower-loss method on average in **each group on every tile**. At the original corner both pooled values were negative, −0.462 and −0.717. These are averages over groups of blocks. They give no count of individual correct decisions.

## How much can the sampled positions matter?

At thirteen of the sixteen positions the pooled loss favoured Level. The remaining three favoured Change. To check sensitivity, select the same k distinct positions on every tile and give them equal weight. Sorting the sixteen pooled gaps gives the smallest possible mean for each k by taking the k smallest gaps. The largest follows from the k largest. The [complete output](allocation.txt) gives both bounds for every k.

* Eight positions can still favour Change. The smallest mean gap is −0.020846.
* Any nine or more favour Level. The smallest nine-position mean is +0.005257.

The latter conclusion extends to any common set of nonnegative weights summing to one with no single position carrying more than 1/9. Moving weight toward the smallest gap until each successive position hits the cap produces the nine-position minimum. This bound concerns the pooled comparison on the same sampled blocks. It does not guarantee seven tile wins, address arbitrary probe selection by block, or establish a population effect. The [original primary comparison](Plan.md) still failed. None of the positions constitute new independent trials.

## Reproduction

Run `python selector/allocation.py` for the [calculation](allocation.py) and `python selector/position_figure.py` for the [figure](position_figure.py). The [independent checks](test_allocation.py) enumerate 3,584 binary loss and assignment examples, test all 65,535 nonempty subsets of positions against the sorted bounds, and reject seven altered records. Calculations use exact fractions of the published decimal entries. Printed summaries round at the end.
