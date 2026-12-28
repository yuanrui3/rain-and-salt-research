# Balancing lamp orders within folds still permits opposite rankings

The four groups excluded from fitting had 45, 42, 39 and 38 storm pairs. We kept 41 uses of each order overall and required the four counts within each fold to differ by at most one. Exactly **48 count tables** satisfy both requirements.

Every one of those tables allowed either sign of the packed squared drift gap between the higher weight fit and each control, considered separately. Even someone who knows all sixteen counts could reach the wrong conclusion by ignoring which storms got which orders. The test uses the same 164 inspected synthetic pairs throughout.

| Higher weight minus control | Packed squared drift range × 10⁹ | Tables allowing both signs |
|---|---:|---:|
| main | −83.159 to 145.294 | 48 of 48 |
| scaled | −63.975 to 163.199 | 48 of 48 |
| coarse | −45.829 to 464.620 | 48 of 48 |

These ranges span all allowed assignments across all tables. A particular table need not attain both endpoints. Every packed and raw absolute error gap stayed positive, as did every raw squared drift gap. Each of the twelve ranges kept more than 99.99% of its [previous width](BalancedSweep.md). See the [complete table](sweep-folds.txt) for the retained fractions, including the small reductions.

## How the bounds were checked

For each allowed fold quota we used the same integer loss differences as before. We filled unused quota slots with extra rows. Moving such a row out of its designated column costs more than the sum of every real row's possible variation. We then checked the assignment counts and an exact matching dual bound on the original rows with no fillers.

For a fixed count table we can add the four independent fold minima and likewise the maxima. We enumerated the count tables once by rows and again by columns. The [tests](test_sweep_folds.py) exhaustively check smaller assignments, including exact ties. In the [report](sweep-folds.txt), yes and no count tables where a sign reversal was possible or impossible. The last column tests the combined range.

The [plan](SweepFoldsPlan.md) concerns possible assignments after seeing costs. A reversal in every count table does not mean that most assignments reverse a ranking or that one assignment reverses all three.
