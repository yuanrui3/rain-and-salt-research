# Did the disappearing sites get easier to predict?

**For the neural material the answer was no.** Its average error fell on both fixed sets reported in the [earlier comparison](CohortResults.md). Among the 63 sites that left the jointly wet set, the mean error rose slightly for both roughness and normals. For the fitted table, both errors fell on those same sites.

This is a retrospective calculation on the same 8 s and 10 s observations of a synthetic stamp. The score is error in the signed material change caused by the stamp. It remains defined when a surface dries. At 8 s, 119 sites were wet in both branches. By 10 s, 56 of those still were. We can recover the change for the other 63 without looking at individual sites.

Let A and B denote the mean error changes on the fixed sets of 119 and 56, respectively. The change on the remaining sites is (119A − 56B)/63. Negative values mean improvement. The two columns of changes below are in millionths of the respective error units.

| Method | Roughness on 63 | Normal on 63 | Roughness crossing | Normal crossing |
| --- | ---: | ---: | ---: | ---: |
| Neural | +1.807 | +1.252 | 0.1272 | 0.1495 |
| Table | −2.053 | −52.530 | 0.0455 | 0.2188 |
| Frozen | +1601.502 | +497.627 | 0.0773 | None |
| Base | −1012.616 | +214.150 | 0.5591 | None |
| Omitted | −1957.539 | +214.150 | 0.7615 | None |

## How much weight reverses the apparent trend?

Keep the original 8 s mean. At 10 s give the 56 remaining sites weight one each and the 63 departing sites weight z each, ranging from zero to one. This changes only how errors are averaged. With T the original change between the two different sets, the change now equals

    [56(1−z)T + 119z A] / (56 + 63z).

The crossing columns give z at zero change. Below each listed crossing the error rises and above it the error falls. None means there is no crossing on this interval. For example, at z = 0.14 the neural roughness trend already shows improvement while the neural normal trend still shows deterioration. The same material and predictions give both outcomes.

The [arithmetic check](test_cohort_exit.py) starts with the published table, recomputes each result using both membership terms and allows one unit in the last printed decimal for each input. The classifications at 0.14 clear the original tie tolerance. The example weight was chosen after inspection. It describes sensitivity to averaging, without choosing an evaluation mask or estimating real drying rates. Neither the mean for the 63 sites nor the mean for the 56 describes every individual site.
