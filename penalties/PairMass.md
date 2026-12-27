# Balancing folds leaves substantial freedom within each fold

Moving **0.327%** of total weight among the 164 synthetic storm pairs can erase the continuous roughness ranking while preserving every fold total. For continuous normal drift the corresponding value is **0.356%**. Both are smaller than the original weight of one pair, about 0.610%. In contrast, moving weight [between whole folds](FoldMass.md) with their internal proportions fixed requires at least 19.30% to tie any of the five comparisons.

These are minimum changes to scoring weights. No fit, forecast or material input changes. In each comparison a different choice of weights is allowed. A [common transfer](SharedMass.md) also reverses both continuous rankings while preserving the other three directions.

## Distances to equality

Each pair starts with weight 1/164. In the two pair columns its weight may range from zero to 2/164. Fixed keeps all original fold totals. Free keeps only the global total. Whole uses the earlier whole-fold model, without the pair cap. Delta is the new whole-fold distance minus the one obtained from printed fold RMS values. All numbers are fractions of total weight, measured as half the sum of absolute weight changes.

| Channel | Whole | Delta | Fixed | Free |
|---|---:|---:|---:|---:|
| ice | 0.73478908 | +3.5967e-12 | 0.0851308873 | 0.0816732986 |
| byte_rough | 0.24510480 | -2.8855e-13 | 0.0228871912 | 0.0222252575 |
| byte_normal | 0.40971783 | +5.4796e-12 | 0.0255420602 | 0.0254312078 |
| continuous_rough | 0.22642825 | -1.7157e-12 | 0.0032657181 | 0.0032657181 |
| continuous_normal | 0.19297533 | +2.0523e-13 | 0.0035581019 | 0.0035581019 |

All ten pair problems also allowed a strict reversal beyond the minimum tie distance. For both continuous channels the fixed and free optima were exactly equal using the stored energies. The effect of recomputing the whole-fold result was below six trillionths in each case. These checks concern the original numerical scores. They do not estimate a likelihood of reversal or a visible difference.

## Constructing and verifying a tie

For each pair let d be its difference in squared drift, oriented so the original mean is positive. RMS equality is equivalent to a zero weighted sum of d. Within each allowed block, move weight from its largest d to its smallest, then from the second largest to the second smallest, and so on. Each move has capacity u = 1/164. Combine the blocks by decreasing gain per unit moved. Stop on reaching zero, using a fractional final move if needed.

To check minimality let λ be the gain per unit on the last move. Let r be original minus new weight and choose any center c separately in each block. Since r sums to zero there, the reduction in the weighted gap is the sum of (d − c)r. For each term,

    (d − c)r ≤ λ |r| / 2 + u max(0, |d − c| − λ/2).

The first terms sum to λ times the distance. Choose c as a median of all endpoints d ± λ/2 in that block. This minimizes the sum of distances to the intervals because distance to an interval is half the sum of distances to its endpoints minus half its length. At each computed tie the bound equals the entire starting gap. Since λ is positive, moving less weight cannot suffice. To check strict reversal separately, fill each block's lowest d values to capacity first and test whether the resulting sum is negative.

The [plan](PairMassPlan.md) followed the fold analysis and [individual omissions](Concentration.md). The [implementation](pair_mass.py) takes exact ratios of binary64 pair energies before subtraction. The [test](test_pair_mass.py) independently enumerates vertices on small examples, including odd blocks and impossible ties. Run `python -B penalties/test_pair_mass.py`.
