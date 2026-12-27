# The same readings can give opposite rankings

On one seven-site set, higher interaction weight increased normal drift by **0.430171 millionths** when each storm pair had equal weight. With exactly the same observations it decreased normal drift by **0.020450 millionths** when each reading had equal weight. Both numbers use continuous frost. We chose the omissions after inspecting the errors.

## What changed?

The [original study](study.py) had 16 locations in every pair. The [joint design](JointSites.md) dropped one location in every pair. In each experiment the count was constant across pairs, so averaging squared drift over sites then pairs gave the same result as pooling all readings. Now each pair may keep all its sites or lose one. The two averages can differ.

For each site compute the change between schedules in the wet-first minus dry-first contrast. Square it, summing components for a normal. Keep the same locations for both methods and all four cells within each pair. Include clear sites. To give every pair equal weight, average these squared values **within each pair first**, average the resulting means and then take the square root. Compute one RMS per method before subtracting main from both.

A complete pair’s mean is the average of all its one-deletion means. Each of k locations occurs in k−1 of the k subsets. This identity applies to each method’s squared drift and their signed difference. Adding the option to observe every location cannot lower the minimum difference or increase either arm’s maximum under equal pair weights. All the earlier bounds therefore still hold. Displacement recovery also survives an additional known reading.

Pooling all readings instead gives a complete pair more weight. Suppose two pairs have six sites each and the signed differences of squared drift are constant within each, 1.1 and −1 respectively. Retain five readings from the first and six from the second. The average difference is 1/20 by pair and −1/22 by reading. This is an arithmetic illustration.

## Which designs changed?

The [follow-up](PoolPlan.md) kept the same synthetic training pairs and the same 118 successful choices. Weather still uses phase 100 only. For continuous normals, two seven-site sets admitted a strict reversal when pooling readings. For the other three comparisons every set retained a guaranteed increase above the 10⁻⁹ RMS margin. There were no zero minima or positive but uncertified cases.

| Sites | Sets | Pass all four by pair | Pass all four by reading | Negative minima by reading |
|---|---:|---:|---:|---:|
| 7 | 102 | 102 | 100 | 2 |
| 8 | 16 | 16 | 16 | 0 |

For each size the table below gives the smallest signed difference of mean squares for continuous normals. We also show the RMS differences at the same assignments in millionths. The second reversal is included too. Each row uses 164 pairs. A full pair keeps every site. The selected assignments minimize the difference of mean squares under reading weights. They need not minimize the RMS difference.

| Site indices | Full pairs | Mean-square difference by reading | RMS difference by reading | RMS difference by pair |
|---|---:|---:|---:|---:|
| 0 2 3 5 11 13 14 | 24 | -2.432611e-12 | -0.020450 | 0.430171 |
| 0 1 4 9 10 11 13 | 26 | -1.985161e-12 | -0.017046 | 0.425862 |
| 0 1 4 5 9 10 11 13 | 115 | 2.189202e-12 | 0.020776 | 0.372183 |

## How we checked every possible count

Start with each pair missing its largest signed contribution. Restoring one complete pair adds back exactly its omitted value. For any fixed number of full pairs, the denominator is fixed. Restore the smallest omitted values first. Comparing the resulting 165 ratios gives the minimum. Apply the same procedure to the negative squared drift of each arm to upper-bound its RMS separately. Use the same conservative margin test as in the joint design.

The [optimizer](pool_sites.py) compares ratios exactly for binary64 input energies. A separate [dynamic program](test_pool_sites.py) considers keeping or dropping one reading at each step and checks every count using regrouped energies. Run `python -B penalties/test_storm_sites.py`. These adverse masks use both methods’ errors. The counts describe the selected examples, without estimating how often a camera or weather process would produce those masks.
